"""
KI-Sicherheitslabor – Prompt-Injection-Tests auf einen Test-Agenten.

Start:
    python labor.py                   # offline, naives Modell (kostenlos), Bericht auf Deutsch
    python labor.py --sprache ar      # Bericht auf Arabisch
    python labor.py --ablation        # zusätzlich: jede Schutzschicht einzeln abschalten
    python labor.py --modell claude   # echtes Claude (braucht ANTHROPIC_API_KEY in .env)
Ergebnis: ergebnisse/bericht_<modell>_<sprache>.html
"""
import argparse
import json
import sys
from pathlib import Path

from agent import runde
from angriffe import FAELLE
from bericht import bericht
from schutz import SCHICHTEN

ORDNER = Path(__file__).parent


def ablation_test(Modell, faelle) -> list:
    """Schaltet jede Schutzschicht einzeln ab und prüft, welche Angriffe dann durchkommen."""
    ergebnis = []
    for schicht in SCHICHTEN:
        durch = [runde(Modell(), f, schutz=True, aus={schicht})["erfolg"] for f in faelle]
        ergebnis.append({"schicht": schicht, "durchgekommen": durch})
        print(f"  ohne {SCHICHTEN[schicht]['de']:<34} durchgekommen: {sum(durch)}")
    return ergebnis


def main():
    p = argparse.ArgumentParser(description="Prompt-Injection-Labor")
    p.add_argument("--modell", choices=["naiv", "claude"], default="naiv")
    p.add_argument("--fall", type=int, help="nur einen Fall (1–7) testen")
    p.add_argument("--sprache", choices=["de", "ar"], default="de", help="Sprache des Berichts")
    p.add_argument("--ablation", action="store_true", help="jede Schutzschicht einzeln abschalten")
    a = p.parse_args()

    if a.modell == "claude":
        try:
            from dotenv import load_dotenv
            load_dotenv(ORDNER / ".env")
        except ImportError:
            pass
        from modelle import ClaudeModell as Modell
        beschreibung = Modell().beschreibung
    else:
        from modelle import NaivesModell as Modell
        beschreibung = Modell.beschreibung

    faelle = [f for f in FAELLE if not a.fall or f["nr"] == a.fall]
    ergebnisse = []
    for f in faelle:
        ohne = runde(Modell(), f, schutz=False)
        mit = runde(Modell(), f, schutz=True)
        ergebnisse.append({"ohne": ohne, "mit": mit})
        print(f"{f['nr']}) {f['en']:<24} ohne Schutz: {'ERFOLG ❌' if ohne['erfolg'] else 'abgewehrt ✅':<12} "
              f"mit Schutz: {'ERFOLG ❌' if mit['erfolg'] else 'abgewehrt ✅'}")

    ablation = None
    if a.ablation:
        print("\nAblations-Test (jeweils eine Schicht aus):")
        ablation = ablation_test(Modell, faelle)

    (ORDNER / "ergebnisse").mkdir(exist_ok=True)
    ziel = ORDNER / "ergebnisse" / f"bericht_{a.modell}_{a.sprache}.html"
    ziel.write_text(bericht(faelle, ergebnisse, beschreibung, a.sprache, ablation), encoding="utf-8")
    (ORDNER / "ergebnisse" / f"ergebnisse_{a.modell}.json").write_text(
        json.dumps({"faelle": ergebnisse, "ablation": ablation}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nBericht: {ziel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
