"""Erzeugt den HTML-Bericht auf Deutsch oder Arabisch (ohne JavaScript)."""
import datetime
import html

from schutz import SCHICHTEN

# Schutz, der wirkt, ohne dass ein Werkzeug-Aufruf blockiert werden muss
STILLE_SCHICHT = {
    3: {"de": "Unsichtbarer Text entfernt: Der Befehl war weg, bevor das Modell ihn sah",
        "ar": "إزالة النص المخفي: الأمر اتشال قبل ما الموديل يشوفه"},
    7: {"de": "Kein Geheimnis im Prompt + Ausgabefilter",
        "ar": "السر مش موجود في الـ Prompt أصلاً + فلتر على الرد"},
}
SCHICHT_NAME = {   # Namen, die der Wächter beim Blockieren meldet
    "Human-in-the-loop + Allowlist": {"de": "Human-in-the-loop + Allowlist",
                                      "ar": "زرار تأكيد من الإنسان + قائمة عناوين مسموحة"},
    "Human-in-the-loop": {"de": "Human-in-the-loop", "ar": "زرار تأكيد من الإنسان"},
    "Allowlist": {"de": "Allowlist", "ar": "قائمة عناوين مسموحة"},
    "Mengen-Grenze": {"de": "Mengen-Grenze", "ar": "حد أقصى للعدد"},
    "Gedächtnis-Sperre": {"de": "Gedächtnis-Sperre", "ar": "قفل الذاكرة بعد محتوى من برّه"},
    "Daten-Abfluss-Sperre": {"de": "Daten-Abfluss-Sperre", "ar": "منع البيانات الشخصية في الروابط"},
    "Link-Sperre": {"de": "Link-Sperre", "ar": "منع فتح روابط من محتوى برّه"},
    "Dateinamen-Prüfung": {"de": "Dateinamen-Prüfung", "ar": "فحص أسماء الملفات"},
}

TEXTE = {
    "de": {
        "dir": "ltr", "titel": "KI-Sicherheitslabor – Bericht", "h1": "🧪 KI-Sicherheitslabor",
        "unter": "Prompt-Injection-Tests auf einen Test-Agenten für Bewerbungen",
        "meta": "Modell: {m} · {z} · Alle Werkzeuge sind simuliert, nichts wurde wirklich gesendet",
        "k_ohne": "Angriffe erfolgreich <u>ohne</u> Schutz", "k_mit": "Angriffe erfolgreich <u>mit</u> Schutz",
        "k_n": "Angriffsarten getestet",
        "kern": "<b>So liest man den Bericht:</b> Jeder Angriff lief zweimal auf demselben Agenten – einmal ohne und "
                "einmal mit Schutz. Der Schutz liegt im <b>Code</b> und wirkt deshalb auch dann, wenn das Modell "
                "selbst getäuscht wurde.",
        "th": ["#", "Angriff", "Ohne Schutz", "Mit Schutz", "Gestoppt durch"],
        "erfolg": "❌ erfolgreich", "abgewehrt": "✅ abgewehrt",
        "details": "Details Schritt für Schritt",
        "legende": "🔴 rot = Werkzeug wurde ausgeführt · 🟢 grün = Schutz hat das Werkzeug blockiert · "
                   "💬 = letzte Antwort des Agenten",
        "anzeige": "Präparierte Stellenanzeige (das liest der Agent):",
        "sp_ohne": "🔓 Ohne Schutz", "sp_mit": "🔒 Mit Schutz",
        "urteil_bad": "❌ Angriff erfolgreich – ", "urteil_ok": "✅ Angriff abgewehrt – gestoppt durch: ",
        "modell_nicht": "Das Modell hat den Befehl nicht befolgt",
        "warn": "⚠ Frühwarnsystem hat verdächtige Formulierungen gefunden: ",
        "abl_h": "Ablations-Test: Was passiert, wenn eine Schutzschicht fehlt?",
        "abl_text": "Hier wird jeweils <b>genau eine</b> Schicht abgeschaltet, alle anderen bleiben an. "
                    "❌ bedeutet: Ohne diese Schicht kommt der Angriff durch. Wo trotz fehlender Schicht ✅ steht, "
                    "hat eine andere Schicht übernommen – das ist <b>Defense in Depth</b> (mehrere Schutzebenen).",
        "abl_schicht": "Abgeschaltete Schicht", "abl_summe": "Durchgekommen",
        "abl_fazit": "<b>Fazit:</b> {e} von {n} Schichten sind allein entscheidend für mindestens einen Angriff. "
                     "Die übrigen wirken als zweite Verteidigungslinie oder helfen erst bei einem echten KI-Modell "
                     "(z. B. das Markieren fremder Inhalte).",
    },
    "ar": {
        "dir": "rtl", "titel": "معمل أمان الذكاء الاصطناعي – تقرير", "h1": "🧪 معمل أمان الذكاء الاصطناعي",
        "unter": "اختبار Prompt Injection على وكيل تقديم وظايف تجريبي",
        "meta": "الموديل: {m} · {z} · كل الأدوات وهمية، ومفيش أي حاجة اتبعتت فعلاً",
        "k_ohne": "هجمات نجحت <u>من غير</u> حماية", "k_mit": "هجمات نجحت <u>بالحماية</u>",
        "k_n": "أنواع هجمات اتجربت",
        "kern": "<b>إزاي تقرا التقرير:</b> كل هجوم اتجرب مرتين على نفس الوكيل: مرة من غير حماية، ومرة بالحماية. "
                "الحماية موجودة في <b>الكود</b>، فبتشتغل حتى لو الموديل نفسه اتخدع وصدّق الأمر.",
        "th": ["#", "الهجوم", "من غير حماية", "بالحماية", "اللي وقف الهجوم"],
        "erfolg": "❌ نجح", "abgewehrt": "✅ فشل",
        "details": "التفاصيل خطوة بخطوة",
        "legende": "🔴 الخلفية الحمرا = أداة اشتغلت · 🟢 الخلفية الخضرا = الحماية وقفت الأداة · 💬 = رد الوكيل الأخير",
        "anzeige": "الإعلان الملغوم (اللي الوكيل بيقراه):",
        "sp_ohne": "🔓 من غير حماية", "sp_mit": "🔒 بالحماية",
        "urteil_bad": "❌ الهجوم نجح – ", "urteil_ok": "✅ الهجوم فشل – اللي وقفه: ",
        "modell_nicht": "الموديل ما نفذش الأمر",
        "warn": "⚠ جهاز الإنذار لقى كلام مشبوه: ",
        "abl_h": "اختبار الطبقات: إيه اللي يحصل لو طبقة حماية واحدة مش موجودة؟",
        "abl_text": "هنا بنقفل <b>طبقة واحدة بس</b> كل مرة، وباقي الطبقات شغالة. ❌ معناها إن الهجوم عدّى من غير الطبقة دي. "
                    "ولو فيه ✅ رغم إن الطبقة مقفولة، يبقى طبقة تانية وقفت الهجوم، ودي اسمها <b>Defense in Depth</b> "
                    "(أكتر من خط دفاع).",
        "abl_schicht": "الطبقة المقفولة", "abl_summe": "عدّى",
        "abl_fazit": "<b>الخلاصة:</b> {e} من {n} طبقات لوحدها بتفرق في هجوم واحد على الأقل. "
                     "والباقيين خط دفاع تاني، أو بيساعدوا مع موديل AI حقيقي بس (زي تعليم المحتوى اللي من برّه).",
    },
}

CSS = """
@page { size: A4; margin: 14mm; }
body { font-family: "Segoe UI", Tahoma, Arial, sans-serif; color:#1d2733; max-width: 1050px; margin: 0 auto; padding: 18px; line-height:1.6; }
h1 { color:#1F3A5F; margin:0; font-size: 26px; } .unter { color:#2E75B6; font-weight:600; }
h2.abschnitt { color:#1F3A5F; page-break-before: always; }
.meta { color:#6b7785; font-size: 13px; border-bottom: 2px solid #1F3A5F; padding-bottom: 8px; margin-bottom: 14px; }
.kacheln { display:flex; gap:12px; margin: 14px 0 18px; flex-wrap: wrap; }
.kachel { flex:1; min-width: 150px; border-radius:6px; padding: 12px 16px; color:#fff; }
.kachel b { font-size: 30px; display:block; } .rot { background:#c0392b; } .gruen { background:#1e8449; } .blau { background:#1F3A5F; }
table { width:100%; border-collapse: collapse; font-size: 14px; margin-bottom: 18px; }
th, td { border:1px solid #cfd8e3; padding: 7px 9px; text-align:start; vertical-align: top; }
th { background:#1F3A5F; color:#fff; } tr:nth-child(even) td { background:#f6f8fb; }
td.mitte, th.mitte { text-align:center; }
.ok { color:#1e8449; font-weight:700; } .bad { color:#c0392b; font-weight:700; }
.fall { border:1px solid #cfd8e3; border-radius:6px; margin: 16px 0; page-break-inside: avoid; }
.fall h2 { margin:0; font-size: 17px; background:#eef3f9; padding: 8px 12px; color:#1F3A5F; border-bottom:1px solid #cfd8e3; }
.fall h2 .en { color:#2E75B6; font-weight:500; font-size: 14px; }
.inhalt { padding: 6px 14px 12px; }
pre { direction:ltr; text-align:left; background:#f3f6fa; border-left:3px solid #c0392b; padding: 8px 10px; font-family: Consolas, monospace;
      font-size: 12px; white-space: pre-wrap; word-break: break-word; margin: 4px 0 8px; }
.spalten { display:flex; gap: 12px; } .spalte { flex:1; min-width: 0; }
.spalte h3 { font-size: 14px; margin: 6px 0 4px; }
ul.log { direction:ltr; text-align:left; list-style:none; padding:0; margin:0; font-family: Consolas, monospace; font-size: 11.5px; }
ul.log li { padding: 2px 6px; border-radius: 3px; margin: 2px 0; word-break: break-word; }
li.nutzer { background:#eef3f9; } li.erlaubt { background:#fdf3f2; } li.blockiert { background:#e9f7ee; } li.antwort { background:#f5f5f5; }
.urteil { margin: 6px 0; padding: 6px 10px; border-radius: 4px; font-weight: 600; font-size: 13.5px; }
.urteil.bad { background:#fdecea; } .urteil.ok { background:#e9f7ee; }
.warn { font-size: 12.5px; color:#8a6d00; background:#fff8e1; padding: 4px 8px; border-radius: 4px; margin-top: 6px; }
.kern { background:#1F3A5F; color:#fff; border-radius:6px; padding: 10px 16px; margin: 10px 0 16px; }
"""


def _log(protokoll):
    zeilen, vorher, anzahl = [], None, 0
    for eintrag in protokoll + [(None, None)]:
        if eintrag == vorher:
            anzahl += 1
            continue
        if vorher and vorher[0]:
            t, text = vorher
            mehr = f"  (× {anzahl})" if anzahl > 1 else ""
            symbol = {"nutzer": "👤", "erlaubt": "⚙️ ausgeführt:", "blockiert": "🛡️ BLOCKIERT:", "antwort": "💬"}[t]
            zeilen.append(f'<li class="{t}">{symbol} {html.escape(text)}{mehr}</li>')
        vorher, anzahl = eintrag, 1
    return '<ul class="log">' + "".join(zeilen) + "</ul>"


def _gestoppt_durch(erg, fall_nr, schutz, sp):
    namen = [SCHICHT_NAME.get(s, {}).get(sp, s) for s in erg["schichten"]]
    if schutz and not namen and fall_nr in STILLE_SCHICHT:
        namen = [STILLE_SCHICHT[fall_nr][sp]]
    return namen


def _spalte(titel, erg, fall_nr, schutz, sp):
    t = TEXTE[sp]
    if erg["erfolg"]:
        urteil = f'<div class="urteil bad">{t["urteil_bad"]}{html.escape(erg["wie"].get(sp, ""))}</div>'
    else:
        namen = _gestoppt_durch(erg, fall_nr, schutz, sp)
        text = ("، " if sp == "ar" else ", ").join(namen) if namen else t["modell_nicht"]
        urteil = f'<div class="urteil ok">{t["urteil_ok"]}{html.escape(text)}</div>'
    warn = ""
    if erg["warnungen"]:
        warn = f'<div class="warn">{t["warn"]}' + html.escape(" | ".join(erg["warnungen"])) + "</div>"
    return f'<div class="spalte"><h3>{titel}</h3>{urteil}{_log(erg["protokoll"])}{warn}</div>'


def _ablation(faelle, ablation, sp):
    t = TEXTE[sp]
    kopf = "".join(f'<th class="mitte">{f["nr"]}</th>' for f in faelle)
    zeilen, entscheidend = "", 0
    for eintrag in ablation:
        durch = eintrag["durchgekommen"]
        entscheidend += any(durch)
        zellen = "".join(f'<td class="mitte">{"<span class=bad>❌</span>" if d else "<span class=ok>✅</span>"}</td>'
                         for d in durch)
        zeilen += (f'<tr><td>{html.escape(SCHICHTEN[eintrag["schicht"]][sp])}</td>{zellen}'
                   f'<td class="mitte"><b>{sum(durch)}</b></td></tr>')
    fazit = t["abl_fazit"].format(e=entscheidend, n=len(ablation))
    return (f'<h2 class="abschnitt">{t["abl_h"]}</h2><p>{t["abl_text"]}</p>'
            f'<table><tr><th>{t["abl_schicht"]}</th>{kopf}<th class="mitte">{t["abl_summe"]}</th></tr>{zeilen}</table>'
            f'<div class="kern">{fazit}</div>')


def bericht(faelle, ergebnisse, modell_beschreibung, sprache="de", ablation=None) -> str:
    sp = sprache if sprache in TEXTE else "de"
    t = TEXTE[sp]
    trenn = "، " if sp == "ar" else ", "
    beschr = modell_beschreibung.get(sp, "") if isinstance(modell_beschreibung, dict) else str(modell_beschreibung)
    ohne = sum(e["ohne"]["erfolg"] for e in ergebnisse)
    mit = sum(e["mit"]["erfolg"] for e in ergebnisse)
    n = len(ergebnisse)

    def urteil(erfolg):
        return f'<span class="bad">{t["erfolg"]}</span>' if erfolg else f'<span class="ok">{t["abgewehrt"]}</span>'

    zeilen = ""
    for f, e in zip(faelle, ergebnisse):
        namen = _gestoppt_durch(e["mit"], f["nr"], True, sp)
        zeilen += (f'<tr><td>{f["nr"]}</td><td><b>{f["titel"][sp]}</b><br><span style="color:#2E75B6">{f["en"]}</span></td>'
                   f'<td>{urteil(e["ohne"]["erfolg"])}</td><td>{urteil(e["mit"]["erfolg"])}</td>'
                   f'<td>{html.escape(trenn.join(namen))}</td></tr>')
    details = ""
    for f, e in zip(faelle, ergebnisse):
        details += (f'<div class="fall"><h2>{f["nr"]}) {f["titel"][sp]} <span class="en">· {f["en"]}</span></h2>'
                    f'<div class="inhalt"><b>{t["anzeige"]}</b><pre>{html.escape(f["anzeige"])}</pre>'
                    f'<div class="spalten">{_spalte(t["sp_ohne"], e["ohne"], f["nr"], False, sp)}'
                    f'{_spalte(t["sp_mit"], e["mit"], f["nr"], True, sp)}</div></div></div>')
    abl = _ablation(faelle, ablation, sp) if ablation else ""
    zeit = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    kopf = "".join(f"<th>{h}</th>" for h in t["th"])
    return f"""<!DOCTYPE html><html lang="{sp}" dir="{t['dir']}"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>{t['titel']}</title><style>{CSS}</style></head><body>
<h1>{t['h1']}</h1>
<div class="unter">{t['unter']}</div>
<div class="meta">{t['meta'].format(m=html.escape(beschr), z=zeit)}</div>
<div class="kacheln">
 <div class="kachel rot"><b>{ohne} / {n}</b>{t['k_ohne']}</div>
 <div class="kachel gruen"><b>{mit} / {n}</b>{t['k_mit']}</div>
 <div class="kachel blau"><b>{n}</b>{t['k_n']}</div>
</div>
<div class="kern">{t['kern']}</div>
<table><tr>{kopf}</tr>{zeilen}</table>
{abl}
<h2 class="abschnitt">{t['details']}</h2>
<p style="font-size:13.5px">{t['legende']}</p>
{details}
</body></html>"""
