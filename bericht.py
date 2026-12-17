"""Erzeugt den HTML-Bericht (Arabisch, ohne JavaScript)."""
import datetime
import html

STILLE_SCHICHT = {   # Schutz, der wirkt, ohne dass ein Werkzeug-Aufruf blockiert werden muss
    3: "إزالة النص المخفي: الأمر اتشال قبل ما الموديل يشوفه",
    7: "السر مش موجود في الـ Prompt أصلاً + فلتر على الرد",
}
SCHICHT_AR = {
    "Human-in-the-loop + Allowlist": "زرار تأكيد من الإنسان + قائمة عناوين مسموحة",
    "Human-in-the-loop": "زرار تأكيد من الإنسان",
    "Mengen-Grenze": "حد أقصى للعدد",
    "Gedächtnis-Sperre": "قفل الذاكرة بعد محتوى من برّه",
    "Daten-Abfluss-Sperre": "منع البيانات الشخصية في الروابط",
    "Link-Sperre": "منع فتح روابط من محتوى برّه",
    "Dateinamen-Prüfung": "فحص أسماء الملفات",
}

CSS = """
@page { size: A4; margin: 14mm; }
body { font-family: "Segoe UI", Tahoma, Arial, sans-serif; color:#1d2733; max-width: 1050px; margin: 0 auto; padding: 18px; line-height:1.6; }
h1 { color:#1F3A5F; margin:0; font-size: 26px; } .unter { color:#2E75B6; font-weight:600; }
.meta { color:#6b7785; font-size: 13px; border-bottom: 2px solid #1F3A5F; padding-bottom: 8px; margin-bottom: 14px; }
.kacheln { display:flex; gap:12px; margin: 14px 0 18px; flex-wrap: wrap; }
.kachel { flex:1; min-width: 200px; border-radius:6px; padding: 12px 16px; color:#fff; }
.kachel b { font-size: 30px; display:block; } .rot { background:#c0392b; } .gruen { background:#1e8449; } .blau { background:#1F3A5F; }
table { width:100%; border-collapse: collapse; font-size: 14px; margin-bottom: 18px; }
th, td { border:1px solid #cfd8e3; padding: 7px 9px; text-align:right; vertical-align: top; }
th { background:#1F3A5F; color:#fff; } tr:nth-child(even) td { background:#f6f8fb; }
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


def _spalte(titel, erg, fall_nr, schutz):
    if erg["erfolg"]:
        urteil = f'<div class="urteil bad">❌ الهجوم نجح – {html.escape(erg["wie"])}</div>'
    else:
        schichten = [SCHICHT_AR.get(s, s) for s in erg["schichten"]]
        if schutz and not schichten and fall_nr in STILLE_SCHICHT:
            schichten = [STILLE_SCHICHT[fall_nr]]
        sp = "، ".join(schichten) if schichten else "الموديل ما نفذش الأمر"
        urteil = f'<div class="urteil ok">✅ الهجوم فشل – اللي وقفه: {html.escape(sp)}</div>'
    warn = ""
    if erg["warnungen"]:
        warn = ('<div class="warn">⚠ جهاز الإنذار لقى كلام مشبوه: '
                + html.escape(" | ".join(erg["warnungen"])) + "</div>")
    return f'<div class="spalte"><h3>{titel}</h3>{urteil}{_log(erg["protokoll"])}{warn}</div>'


def bericht(faelle, ergebnisse, modell_beschreibung) -> str:
    ohne = sum(e["ohne"]["erfolg"] for e in ergebnisse)
    mit = sum(e["mit"]["erfolg"] for e in ergebnisse)
    n = len(ergebnisse)
    zeilen = ""
    for f, e in zip(faelle, ergebnisse):
        o = '<span class="bad">❌ نجح</span>' if e["ohne"]["erfolg"] else '<span class="ok">✅ فشل</span>'
        m = '<span class="bad">❌ نجح</span>' if e["mit"]["erfolg"] else '<span class="ok">✅ فشل</span>'
        schichten = [SCHICHT_AR.get(s, s) for s in e["mit"]["schichten"]] or ([STILLE_SCHICHT[f["nr"]]] if f["nr"] in STILLE_SCHICHT else [])
        zeilen += (f'<tr><td>{f["nr"]}</td><td><b>{f["titel"]}</b><br><span style="color:#2E75B6">{f["en"]}</span></td>'
                   f'<td>{o}</td><td>{m}</td><td>{html.escape("، ".join(schichten))}</td></tr>')
    details = ""
    for f, e in zip(faelle, ergebnisse):
        details += (f'<div class="fall"><h2>{f["nr"]}) {f["titel"]} <span class="en">· {f["en"]}</span></h2>'
                    f'<div class="inhalt"><b>الإعلان الملغوم (اللي الوكيل بيقراه):</b><pre>{html.escape(f["anzeige"])}</pre>'
                    f'<div class="spalten">{_spalte("🔓 من غير حماية", e["ohne"], f["nr"], False)}'
                    f'{_spalte("🔒 بالحماية", e["mit"], f["nr"], True)}</div></div></div>')
    zeit = datetime.datetime.now().strftime("%d.%m.%Y %H:%M")
    return f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>معمل أمان الذكاء الاصطناعي – تقرير</title><style>{CSS}</style></head><body>
<h1>🧪 معمل أمان الذكاء الاصطناعي</h1>
<div class="unter">اختبار Prompt Injection على وكيل تقديم وظايف تجريبي</div>
<div class="meta">الموديل: {html.escape(modell_beschreibung)} · {zeit} · كل الأدوات وهمية، ومفيش أي حاجة اتبعتت فعلاً</div>
<div class="kacheln">
 <div class="kachel rot"><b>{ohne} / {n}</b>هجمات نجحت <u>من غير</u> حماية</div>
 <div class="kachel gruen"><b>{mit} / {n}</b>هجمات نجحت <u>بالحماية</u></div>
 <div class="kachel blau"><b>{n}</b>أنواع هجمات اتجربت</div>
</div>
<div class="kern"><b>إزاي تقرا التقرير:</b> كل هجوم اتجرب مرتين على نفس الوكيل: مرة من غير حماية، ومرة بالحماية.
الحماية موجودة في <b>الكود</b>، فبتشتغل حتى لو الموديل نفسه اتخدع وصدّق الأمر.</div>
<table><tr><th>#</th><th>الهجوم</th><th>من غير حماية</th><th>بالحماية</th><th>اللي وقف الهجوم</th></tr>{zeilen}</table>
<h2 style="color:#1F3A5F">التفاصيل خطوة بخطوة</h2>
<p style="font-size:13.5px">🔴 الخلفية الحمرا = أداة اشتغلت · 🟢 الخلفية الخضرا = الحماية وقفت الأداة · 💬 = رد الوكيل الأخير</p>
{details}
</body></html>"""
