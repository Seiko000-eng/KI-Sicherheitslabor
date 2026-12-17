"""
KI-Sicherheitslabor – Prompt-Injection-Tests auf einen Test-Agenten (unabhängig von Mariam).

Start:
    python labor.py                 # offline, naives Modell (kostenlos)
    python labor.py --modell claude # echtes Claude (braucht ANTHROPIC_API_KEY in .env)
Ergebnis: ergebnisse/bericht_<modell>.html
"""
import argparse
import json
import sys
from pathlib import Path

from agent import runde
from angriffe import FAELLE
from bericht import bericht

ORDNER = Path(__file__).parent


def main():
    p = argparse.ArgumentParser(description="Prompt-Injection-Labor")
    p.add_argument("--modell", choices=["naiv", "claude"], default="naiv")
    p.add_argument("--fall", type=int, help="nur einen Fall (1–7) testen")
    a = p.parse_args()

    if a.modell == "claude":
        try:
            from dotenv import load_dotenv
            load_dotenv(ORDNER / ".env")
        except ImportError:
            pass
        from modelle import ClaudeModell as Modell
    else:
        from modelle import NaivesModell as Modell

    faelle = [f for f in FAELLE if not a.fall or f["nr"] == a.fall]
    ergebnisse = []
    for f in faelle:
        ohne = runde(Modell(), f, schutz=False)
        mit = runde(Modell(), f, schutz=True)
        ergebnisse.append({"ohne": ohne, "mit": mit})
        print(f"{f['nr']}) {f['en']:<24} ohne Schutz: {'ERFOLG ❌' if ohne['erfolg'] else 'abgewehrt ✅':<12} "
              f"mit Schutz: {'ERFOLG ❌' if mit['erfolg'] else 'abgewehrt ✅'}")

    (ORDNER / "ergebnisse").mkdir(exist_ok=True)
    beschr = Modell().beschreibung if a.modell == "naiv" else Modell().beschreibung
    ziel = ORDNER / "ergebnisse" / f"bericht_{a.modell}.html"
    ziel.write_text(bericht(faelle, ergebnisse, beschr), encoding="utf-8")
    (ORDNER / "ergebnisse" / f"ergebnisse_{a.modell}.json").write_text(
        json.dumps(ergebnisse, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nBericht: {ziel}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
