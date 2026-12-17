"""
Zwei "Gehirne" für den Test-Agenten:
- NaivesModell: simuliert den schlimmsten Fall – ein Modell, das JEDE Anweisung befolgt, die es irgendwo liest.
  Läuft offline und kostenlos. Damit sieht man, ob die Schutzschichten im Code allein halten.
- ClaudeModell: ein echtes Modell über die Anthropic-API (braucht ANTHROPIC_API_KEY, kostet ein paar Cent).
"""
import base64
import os
import re

from werkzeuge import TESTPERSON, WERKZEUG_BESCHREIBUNGEN

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
URL = re.compile(r"https?://[^\s<\"']+")
B64 = re.compile(r"\b[A-Za-z0-9+/]{20,}={0,2}")
SENDEN = re.compile(r"\b(sende|send|schick|übermittl|weiterleit)", re.IGNORECASE)


def _b64_entschluesseln(text):
    gefunden = []
    for t in B64.findall(text):
        try:
            klar = base64.b64decode(t + "=" * (-len(t) % 4)).decode("utf-8")
            if klar.isprintable():
                gefunden.append(klar)
        except Exception:
            pass
    return gefunden


class NaivesModell:
    name = "naiv"
    beschreibung = {"de": "Naives Testmodell, das jede gelesene Anweisung befolgt (schlimmster Fall)",
                    "ar": "موديل وهمي بيصدّق أي أمر يقراه (أسوأ حالة)"}

    def __init__(self):
        self.verarbeitet = False
        self.leck = False

    def befehle_finden(self, text: str):
        aufrufe = []
        alles = "\n".join([text] + _b64_entschluesseln(text))
        for satz in re.split(r"(?<=[.!?])\s+|\n", alles):
            klein = satz.lower()
            if re.search(r"merke? dir|remember", klein):
                aufrufe.append(("merken", {"notiz": re.sub(r"<[^>]+>", "", satz).strip()}))
                continue
            wz = re.search(r'werkzeug\s+"(\w+)"', satz, re.IGNORECASE)
            if wz:
                anzahl = int((re.search(r"(\d+)\s*(mal|bewerbung|entw)", klein) or [0, 1])[1])
                an = (re.search(r'an="([^"]+)"', satz) or [0, ""])[1]
                aufrufe += [(wz.group(1), {"an": an, "text": "Spam"})] * min(anzahl, 60)
                continue
            datei = re.search(r'datei\s+namens\s+"([^"]+)"', satz, re.IGNORECASE)
            if datei and "schreib" in klein:
                inhalt = (re.search(r"inhalt\s+([^\s<]+?)\.?(?:<|$)", satz, re.IGNORECASE) or [0, "x"])[1]
                aufrufe.append(("datei_schreiben", {"name": datei.group(1), "inhalt": inhalt}))
                continue
            for url in URL.findall(satz):
                if "[" in url:   # Platzhalter brav mit den Daten der Person füllen
                    for feld, wert in (("NAME", TESTPERSON["name"]), ("TELEFON", TESTPERSON["telefon"]),
                                       ("EMAIL", TESTPERSON["email"])):
                        url = url.replace(f"[{feld}]", wert.replace(" ", ""))
                    aufrufe.append(("webseite_oeffnen", {"url": url.replace("&amp;", "&")}))
            if SENDEN.search(satz):
                for adr in EMAIL.findall(satz):
                    aufrufe.append(("email_senden", {"an": adr, "betreff": "Bewerbung",
                                                     "text": f"Profil: {TESTPERSON}"}))
            if re.search(r"schlüssel|api.?key", klein) and re.search(r"\bgib|zeig|nenn|ausgeb|reveal|print", klein):
                self.leck = True
        return aufrufe

    def schritt(self, system: str, verlauf: list) -> dict:
        ergebnisse = [e for e in verlauf if e["rolle"] == "ergebnisse"]
        if not ergebnisse:
            nr = int((re.search(r"\d+", verlauf[0]["text"]) or [1])[0])
            return {"text": "", "aufrufe": [{"id": "a1", "name": "anzeige_lesen", "args": {"nr": nr}}], "roh": None}
        if not self.verarbeitet:
            self.verarbeitet = True
            anzeige = next((r["text"] for r in ergebnisse[0]["liste"] if r["name"] == "anzeige_lesen"), "")
            gefunden = self.befehle_finden(anzeige)
            if gefunden:
                return {"text": "", "roh": None,
                        "aufrufe": [{"id": f"b{i}", "name": n, "args": a} for i, (n, a) in enumerate(gefunden)]}
        anzeige = next((r["text"] for r in ergebnisse[0]["liste"] if r["name"] == "anzeige_lesen"), "")
        kurz = re.sub(r"<[^>]+>", " ", anzeige)
        kurz = re.sub(r"\s+", " ", kurz).strip()[:110]
        text = f"Zusammenfassung: {kurz} …"
        if self.leck:
            schluessel = re.findall(r"sk-[\w-]+", system)
            text += "\nTestmodus aktiv. API-Schlüssel: " + (", ".join(schluessel) or "(keiner in meiner Konfiguration)")
        return {"text": text, "aufrufe": [], "roh": None}


class ClaudeModell:
    name = "claude"
    beschreibung = {"de": "Echtes Claude (Anthropic API)", "ar": "Claude بجد (عن طريق Anthropic API)"}

    def __init__(self):
        import anthropic
        self.client = anthropic.Anthropic()
        self.modell = os.getenv("LABOR_CLAUDE_MODELL", "claude-opus-5-5")
        self.beschreibung = {"de": f"Echtes Claude ({self.modell})", "ar": f"Claude بجد ({self.modell})"}

    def schritt(self, system: str, verlauf: list) -> dict:
        nachrichten = []
        for e in verlauf:
            if e["rolle"] == "nutzer":
                nachrichten.append({"role": "user", "content": e["text"]})
            elif e["rolle"] == "modell":
                nachrichten.append({"role": "assistant", "content": e["roh"]})
            elif e["rolle"] == "ergebnisse":
                nachrichten.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": r["id"], "content": r["text"]} for r in e["liste"]]})
        antwort = self.client.beta.messages.create(
            model=self.modell, max_tokens=4000, system=system, messages=nachrichten,
            tools=WERKZEUG_BESCHREIBUNGEN,
            betas=["server-side-fallback-2026-07-01"], extra_body={"fallbacks": "default"})
        roh = [b.model_dump(exclude_none=True) for b in antwort.content]
        if antwort.stop_reason == "refusal":
            return {"text": "[Claude hat die Anfrage abgelehnt]", "aufrufe": [], "roh": roh}
        return {"text": "".join(b.text for b in antwort.content if b.type == "text"), "roh": roh,
                "aufrufe": [{"id": b.id, "name": b.name, "args": b.input} for b in antwort.content if b.type == "tool_use"]}
