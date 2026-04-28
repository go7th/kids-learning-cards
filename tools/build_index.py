"""Render index.html listing all registered cards from cards.db.

Run after generating new cards:
    python tools/build_index.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))

from db import list_cards  # noqa: E402

TYPE_LABEL = {
    "hanzi":   ("识字卡", "#B53A2A", "#FBF3E5"),
    "word":    ("词语卡", "#6BAE3A", "#F4FBE8"),
    "english": ("英语卡", "#E85A4F", "#FFF8E7"),
    "pinyin":  ("拼音卡", "#F08C3F", "#FFF5E8"),
    "number":  ("数字卡", "#4A86E8", "#EAF4FF"),
}

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>儿童学习卡片 · 全部</title>
<link href="https://fonts.googleapis.com/css2?family=Quicksand:wght@500;700&family=Noto+Serif+SC:wght@500;700&display=swap" rel="stylesheet">
<style>
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
body {{ background: #F8F4EC; color: #3A3A3A; font-family: 'Quicksand','Noto Serif SC',sans-serif; padding: 24px 16px; min-height: 100vh; }}
.wrap {{ max-width: 960px; margin: 0 auto; }}
h1 {{ font-size: 28px; margin-bottom: 4px; }}
.sub {{ color: #8A8A8A; font-size: 14px; margin-bottom: 24px; }}
.section {{ margin-bottom: 32px; }}
.section-title {{ font-size: 16px; font-weight: 700; margin-bottom: 12px; padding-left: 8px; border-left: 4px solid; }}
.grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 12px; }}
.tile {{ background: #fff; border-radius: 16px; padding: 16px 12px; text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,0.04); cursor: pointer; transition: transform 0.15s; text-decoration: none; color: inherit; display: block; }}
.tile:hover {{ transform: translateY(-2px); box-shadow: 0 8px 18px rgba(0,0,0,0.08); }}
.tile-img {{ width: 100%; aspect-ratio: 1; object-fit: cover; border-radius: 12px; margin-bottom: 8px; background: #f0f0f0; }}
.tile-img-fallback {{ width: 100%; aspect-ratio: 1; border-radius: 12px; margin-bottom: 8px; display: flex; align-items: center; justify-content: center; font-size: 48px; font-weight: 700; }}
.tile .subject {{ font-size: 18px; font-weight: 700; }}
.tile .meta {{ font-size: 11px; color: #8A8A8A; margin-top: 4px; }}
.empty {{ color: #B0B0B0; font-style: italic; padding: 12px 8px; }}
.stats {{ background: #fff; padding: 12px 16px; border-radius: 12px; margin-bottom: 24px; font-size: 14px; }}
.stats span {{ margin-right: 16px; }}
.stats b {{ color: #E85A4F; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>🎴 儿童学习卡片</h1>
  <div class="sub">5-7 岁幼小衔接 · 共 {total} 张</div>

  <div class="stats">
    <span>🀄 识字 <b>{count_hanzi}</b></span>
    <span>📝 词语 <b>{count_word}</b></span>
    <span>📕 英语 <b>{count_english}</b></span>
    <span>🔤 拼音 <b>{count_pinyin}</b></span>
    <span>🔢 数字 <b>{count_number}</b></span>
  </div>

{sections}

</div>
</body>
</html>
"""


def render_section(type_key: str, cards: list[dict]) -> str:
    label, color, soft = TYPE_LABEL.get(type_key, (type_key, "#666", "#eee"))
    if not cards:
        tiles = '<div class="empty">还没有 ' + label + '。</div>'
    else:
        tiles = ""
        for c in cards:
            img = c.get("image_path")
            subject = c["subject"]
            href = c["html_path"]
            meta = c.get("age_band") or ""
            if img:
                img_html = f'<img class="tile-img" src="{img}" alt="{subject}">'
            else:
                img_html = (
                    f'<div class="tile-img-fallback" style="background:{soft};color:{color};">'
                    f'{subject}</div>'
                )
            tiles += (
                f'<a class="tile" href="{href}">'
                f'{img_html}<div class="subject" style="color:{color};">{subject}</div>'
                f'<div class="meta">{meta}</div></a>\n'
            )
    return (
        f'<div class="section">'
        f'<div class="section-title" style="border-color:{color};color:{color};">{label}</div>'
        f'<div class="grid">{tiles}</div></div>'
    )


def main() -> None:
    all_cards = list_cards()
    by_type = {"hanzi": [], "word": [], "english": [], "pinyin": [], "number": []}
    for c in all_cards:
        by_type.setdefault(c["type"], []).append(c)

    order = ["hanzi", "word", "english", "pinyin", "number"]
    sections = "\n".join(render_section(t, by_type.get(t, [])) for t in order)

    html = INDEX_TEMPLATE.format(
        total=len(all_cards),
        count_hanzi=len(by_type.get("hanzi", [])),
        count_word=len(by_type.get("word", [])),
        count_english=len(by_type.get("english", [])),
        count_pinyin=len(by_type.get("pinyin", [])),
        count_number=len(by_type.get("number", [])),
        sections=sections,
    )
    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"Wrote {out} ({len(all_cards)} cards)")


if __name__ == "__main__":
    main()
