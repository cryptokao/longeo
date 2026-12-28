#!/usr/bin/env python3
"""สร้างหน้าความรู้จาก _src/*.md: python3 _src/build.py (ต้องมี pip install markdown)"""
import html, json, re, sys
from datetime import date
from pathlib import Path
import markdown
ROOT = Path(__file__).resolve().parent.parent
BASE = "https://cryptokao.github.io/longeo/"   # เปลี่ยนที่เดียวเมื่อมีโดเมนของตัวเอง
e = html.escape
pages = []
for f in sorted((ROOT / "_src").glob("*.md")):
    head, body = f.read_text("utf-8").split("\n---\n", 1)
    m = dict(l.split(": ", 1) for l in head.strip().splitlines())
    m["slug"], m["body"] = f.stem, body
    for k in ("title", "desc", "published", "updated", "related"):
        if k not in m: sys.exit(f"{f.name}: ขาด {k}")
    if not re.fullmatch(r"[a-z0-9-]+", f.stem): sys.exit(f"{f.name}: slug ไม่ถูก")
    pages.append(m)
by = {p["slug"]: p for p in pages}
FOOT = """<footer><p>จัดทำโดย Longeo ซึ่งดูแลโดยนักธุรกิจแอมเวย์อิสระ ไม่ใช่เว็บทางการของแอมเวย์ เราได้รายได้เมื่อคุณซื้อ Atmosphere และได้ค่าคอมมิชชันจากร้านของบางรุ่นที่ลิงก์ไว้ เนื้อหาเขียนโดยใช้ AI ช่วย ตัวเลขเป็นค่าประมาณเพื่อช่วยเลือกซื้อ ไม่ใช่คำแนะนำทางการแพทย์</p><p><a href="../privacy/">นโยบายความเป็นส่วนตัว</a></p></footer>"""
def shell(title, desc, path, main, ld):
    u = BASE + path
    return f"""<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><title>{e(title)} | Longeo</title>
<meta name="description" content="{e(desc)}"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="theme-color" content="#061b1a">
<link rel="canonical" href="{u}"><meta property="og:type" content="article"><meta property="og:url" content="{u}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<link rel="stylesheet" href="../a.css"><script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script></head>
<body><header><a class="b" href="../">Longeo</a><a href="../guide/">ความรู้ทั้งหมด</a></header><main>
{main}
</main>{FOOT}</body></html>
"""
TH = "ม.ค. ก.พ. มี.ค. เม.ย. พ.ค. มิ.ย. ก.ค. ส.ค. ก.ย. ต.ค. พ.ย. ธ.ค.".split()
def thai(s): d = date.fromisoformat(s); return f"{d.day} {TH[d.month-1]} {d.year+543}"
def links(ps): return '<ul class="more">' + "".join(f'<li><a href="../{p["slug"]}/">{e(p["title"])}</a></li>' for p in ps) + "</ul>"
def write(path, s): (ROOT / path).mkdir(exist_ok=True); (ROOT / path / "index.html").write_text(s, "utf-8")
for p in pages:
    rel = p["related"].split()
    bad = [r for r in rel if r not in by] + [x for x in re.findall(r"\]\(\.\./([a-z0-9-]+)/", p["body"]) if x not in by and not (ROOT / x).is_dir()]
    if bad: sys.exit(f'{p["slug"]}: ลิงก์ไปหน้าที่ไม่มี {bad}')
    b = markdown.markdown(p["body"], extensions=["tables", "sane_lists"]).replace("<table>", '<div class="t"><table>').replace("</table>", "</table></div>")
    b = re.sub(r"(\d) (ตร\.ม\.|ลบ\.ม\.)", "\\1\u00a0\\2", b)
    main = f'<h1>{e(p["title"])}</h1><p class="d">อัปเดต {thai(p["updated"])}</p>\n{b}\n<h2>เช็กห้องของคุณฟรี</h2><p>ใส่เขตที่อยู่และขนาดห้อง แล้วดูว่าควรใช้เครื่องแรงเท่าไหร่และวางตรงไหน</p><p><a class="cta" href="../">เช็กห้องของฉัน</a></p><h2>อ่านต่อ</h2>{links([by[r] for r in rel])}'
    org = {"@type": "Organization", "name": "Longeo", "url": BASE}
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": p["title"], "description": p["desc"], "inLanguage": "th", "datePublished": p["published"], "dateModified": p["updated"], "mainEntityOfPage": f'{BASE}{p["slug"]}/', "author": org, "publisher": org}
    write(p["slug"], shell(p["title"], p["desc"], p["slug"] + "/", main, ld))
gt, gd = "ความรู้เรื่องฝุ่นและอากาศในคอนโด", "วิธีเลือกขนาดเครื่องฟอกอากาศ อ่านค่า CADR จุดวางเครื่อง และการดูแลอากาศในคอนโด"
new = sorted(pages, key=lambda p: p["published"], reverse=True)
write("guide", shell(gt, gd, "guide/", f"<h1>{gt}</h1><p>{gd}</p>{links(new)}", {"@context": "https://schema.org", "@type": "CollectionPage", "name": gt, "url": BASE + "guide/"}))
last = max(p["updated"] for p in pages)
urls = [("", last), ("guide/", last)] + [(p["slug"] + "/", p["updated"]) for p in pages]
(ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{BASE}{u}</loc><lastmod>{d}</lastmod></url>\n" for u, d in urls) + "</urlset>\n", "utf-8")
print("สร้างแล้ว", len(pages), "หน้า")
