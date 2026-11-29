"""Build CodeChalk notes: src/lessons/lesson-NN.json -> lesson-NN.html (+ lesson-NN.pdf if Chrome/Chromium exists) and index.html.

  python src/build.py

Lesson JSON fields: n, title, sub, big (one-line big idea), sections: [{heading, html}], practice: [html...], answers.
Keep the same simple-English, beginner style as lesson-01..04. Video links come from src/videos.json {"N": "https://youtu.be/ID"}.
"""
import html
import json
import shutil
import subprocess
from pathlib import Path

SRC = Path(__file__).resolve().parent
SITE = SRC.parent
CHANNEL = "https://www.youtube.com/@codechalk_type"


def chrome():
    for c in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"]:
        if Path(c).exists():
            return c
    for c in ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser"]:
        if shutil.which(c):
            return shutil.which(c)
    return None


def ol(items):
    return "<ol>" + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


CSS = """
@import url('https://fonts.googleapis.com/css2?family=Fredericka+the+Great&family=JetBrains+Mono:wght@400;700&family=Nunito:wght@400;700;800&display=swap');
@page { size: A4; margin: 14mm 14mm 16mm; }
* { box-sizing: border-box; }
body { font-family: 'Nunito', Arial, sans-serif; color: #1d2b24; font-size: 11pt; line-height: 1.5; margin: 0; background: #fff; }
.head { background: #1f3a2e; color: #fff; border-radius: 12px; padding: 16px 22px; position: relative; }
.brand { font-family: 'Fredericka the Great', serif; font-size: 15pt; letter-spacing: .5px; }
.brand span { color: #f5c542; }
.lesson { position: absolute; right: 22px; top: 18px; background: #f5c542; color: #1f3a2e; font-weight: 800; border-radius: 20px; padding: 3px 12px; font-size: 10pt; }
h1 { font-family: 'Fredericka the Great', serif; font-weight: 400; font-size: 25pt; margin: 8px 0 0; line-height: 1.15; }
.sub { color: #cfe3d8; margin-top: 2px; }
.big { border-left: 5px solid #f5c542; background: #fff8e1; padding: 10px 14px; margin: 14px 0 6px; font-size: 12pt; font-weight: 700; border-radius: 0 8px 8px 0; }
h2 { font-family: 'Fredericka the Great', serif; font-weight: 400; color: #1f3a2e; font-size: 16pt; margin: 16px 0 4px; border-bottom: 2px dashed #b8cfc3; padding-bottom: 2px; break-after: avoid; }
code { font-variant-ligatures: none; font-feature-settings: 'liga' 0, 'calt' 0; font-family: 'JetBrains Mono', monospace; font-size: 9.5pt; background: #eef4f0; padding: 1px 4px; border-radius: 4px; }
.code { background: #1f3a2e; border-radius: 10px; padding: 10px 14px; margin: 8px 0; break-inside: avoid; }
.code pre { font-variant-ligatures: none; font-feature-settings: 'liga' 0, 'calt' 0; margin: 0; color: #f3f7f4; font-family: 'JetBrains Mono', monospace; font-size: 9.5pt; white-space: pre-wrap; line-height: 1.45; }
.ctitle { color: #f5c542; font-weight: 700; font-size: 9pt; margin-bottom: 4px; font-family: 'JetBrains Mono', monospace; }
.warn { background: #fdecea; border: 1.5px solid #e57368; border-radius: 10px; padding: 6px 14px; break-inside: avoid; }
.warn .code { margin: 6px 0; }
.tip { background: #e8f3ec; border-radius: 8px; padding: 8px 12px; }
.out code { background: #fff8e1; }
table { width: 100%; border-collapse: collapse; margin: 6px 0; break-inside: avoid; }
th { background: #1f3a2e; color: #fff; text-align: left; padding: 6px 8px; font-size: 10pt; }
td { border-bottom: 1px solid #d7e4dc; padding: 6px 8px; vertical-align: top; font-size: 10pt; }
li { margin: 3px 0; }
.practice { background: #f6faf7; border: 2px dashed #1f3a2e; border-radius: 12px; padding: 4px 16px 8px; margin-top: 14px; break-inside: avoid; }
.ans { color: #6b7d73; font-size: 9pt; margin-top: 4px; }
.foot { margin-top: 16px; text-align: center; color: #4a5d53; font-size: 9.5pt; border-top: 1px solid #d7e4dc; padding-top: 8px; }
.foot a { color: #1f3a2e; font-weight: 700; }
"""


def page(L, videos):
    vid = videos.get(str(L["n"]))
    watch = f' · <a href="{vid}">Watch this lesson</a>' if vid else ""
    body = "".join(f"<h2>{s['heading']}</h2>{s['html']}" for s in L["sections"])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Lesson {L['n']}: {html.escape(L['title'])} | CodeChalk notes</title><style>{CSS}</style></head><body>
<div class="head"><div class="brand">Code<span>Chalk</span> · C++ notes</div><div class="lesson">LESSON {L['n']}</div>
<h1>{html.escape(L['title'])}</h1><div class="sub">{html.escape(L['sub'])}</div></div>
<div class="big">{L['big']}</div>
{body}
<div class="practice"><h2>Try it yourself</h2>{ol(L['practice'])}<div class="ans">Answers: {L['answers']}</div></div>
<div class="foot">Free notes from <a href="{CHANNEL}">CodeChalk on YouTube</a>{watch} · Learn C++ from zero. One step at a time.</div>
</body></html>"""


def main():
    videos = json.loads((SRC / "videos.json").read_text(encoding="utf-8")) if (SRC / "videos.json").exists() else {}
    exe = chrome()
    links = []
    for f in sorted((SRC / "lessons").glob("lesson-*.json")):
        L = json.loads(f.read_text(encoding="utf-8"))
        name = f"lesson-{L['n']:02d}"
        h = SITE / f"{name}.html"
        h.write_text(page(L, videos), encoding="utf-8")
        target = f"{name}.html"
        if exe:
            subprocess.run([exe, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
                            f"--print-to-pdf={(SITE / (name + '.pdf')).resolve()}", "--virtual-time-budget=8000",
                            h.resolve().as_uri()], check=True, capture_output=True)
        if (SITE / f"{name}.pdf").exists():
            target = f"{name}.pdf"
        links.append(f'<li><a href="{target}">Lesson {L["n"]}: {html.escape(L["title"])}</a></li>')
        print("built", name, "(pdf)" if target.endswith(".pdf") else "(html only)")
    (SITE / "index.html").write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>CodeChalk notes</title><style>{CSS}
body{{max-width:760px;margin:24px auto;padding:0 16px}}</style></head><body>
<div class="head"><div class="brand">Code<span>Chalk</span></div><h1>Free C++ notes</h1>
<div class="sub">One page per lesson. Learn C++ from zero. One step at a time.</div></div>
<h2>Lessons</h2><ul>{''.join(links)}</ul>
<div class="foot"><a href="{CHANNEL}">Watch the lessons on YouTube</a></div></body></html>""", encoding="utf-8")
    (SITE / ".nojekyll").write_text("")


if __name__ == "__main__":
    main()
