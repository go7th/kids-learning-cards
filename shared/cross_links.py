"""Compute cross-card links from DB.

Rules per card type:
  english "apple" → word card whose subject matches metadata.zh ("苹果")
  word    "苹果"  → english (by metadata.en) + hanzi for each part in metadata.parts
  hanzi   "山"   → all word/english cards whose subject or metadata mentions 山
  number  "5"    → english by metadata.en ("five") + hanzi by metadata.zh ("五")
  pinyin  "b"    → hanzi cards whose metadata.pinyin starts with this initial
                    + chars referenced in metadata.combos (e.g. "bā 八" → 八)

Returns a list of dicts: {type, subject, html_path, label}
"""
from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from db import get_card, list_cards  # noqa: E402

TYPE_LABEL = {
    "hanzi":   "🀄 识字",
    "word":    "📝 词语",
    "english": "📕 英语",
    "pinyin":  "🔤 拼音",
    "number":  "🔢 数字",
}


def _entry(card: dict, *, source_html: str) -> dict[str, Any]:
    """Format a related-card entry, with html_path made relative to source page."""
    src = Path(source_html).parent
    target = Path(card["html_path"])
    try:
        rel = Path("../..") / target  # output/X.html → ../../<type>-card/output/Y.html
        # Compute proper relative path
        from os.path import relpath
        rel = relpath(target, src)
    except ValueError:
        rel = str(target)
    return {
        "type": card["type"],
        "subject": card["subject"],
        "href": str(rel),
        "label": TYPE_LABEL.get(card["type"], card["type"]),
    }


def find_related(card: dict) -> list[dict]:
    """Return related cards for the given card (already as dict from db.list_cards/get_card)."""
    md = card.get("metadata") or {}
    out: list[dict] = []
    src_html = card["html_path"]
    seen = {(card["type"], card["subject"])}

    def add(t: str, s: str) -> None:
        key = (t, s)
        if key in seen:
            return
        c = get_card(t, s)
        if c:
            out.append(_entry(c, source_html=src_html))
            seen.add(key)

    ctype = card["type"]

    if ctype == "english":
        # english.apple → word.苹果
        zh = md.get("zh")
        if zh:
            add("word", zh)
            add("hanzi", zh) if len(zh) == 1 else None

    elif ctype == "word":
        # word.苹果 → english by metadata.en
        en = md.get("en")
        if en:
            add("english", en)
        # → hanzi for each part
        for char in md.get("parts", []):
            add("hanzi", char)

    elif ctype == "hanzi":
        ch = card["subject"]
        # → word cards containing this char in subject or family
        for w in list_cards(type="word"):
            wmd = w.get("metadata") or {}
            if ch in w["subject"] or ch in (wmd.get("family") or []):
                add("word", w["subject"])
        # → english card whose metadata.zh contains this char
        for e in list_cards(type="english"):
            emd = e.get("metadata") or {}
            if ch in (emd.get("zh") or ""):
                add("english", e["subject"])
        # → number whose metadata.zh equals this char
        for n in list_cards(type="number"):
            nmd = n.get("metadata") or {}
            if (nmd.get("zh") or "") == ch:
                add("number", n["subject"])
        # → pinyin card whose subject is the initial of this char's pinyin
        pin = (md.get("pinyin") or "").lower()
        normalized = re.sub(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]",
                            lambda m: "aeiouv"["āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ".index(m.group())//4],
                            pin)
        for p in list_cards(type="pinyin"):
            initial = p["subject"].lower()
            if normalized.startswith(initial):
                add("pinyin", p["subject"])
                break  # one match is enough

    elif ctype == "number":
        en = md.get("en")
        zh = md.get("zh")
        if en:
            add("english", en)
        if zh:
            add("hanzi", zh)
            add("word", zh)

    elif ctype == "pinyin":
        initial = card["subject"]
        # → chars referenced in combos: e.g. "bā 八" → 八
        for combo in md.get("combos", []) or []:
            m = re.search(r"([\u4e00-\u9fff])", combo)
            if m:
                add("hanzi", m.group(1))
        # → hanzi cards whose pinyin starts with this initial
        for h in list_cards(type="hanzi"):
            hpin = ((h.get("metadata") or {}).get("pinyin") or "").lower()
            # strip tone marks for prefix match
            normalized = re.sub(r"[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]",
                                lambda m: "aeiouv"["āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ".index(m.group())//4],
                                hpin)
            if normalized.startswith(initial.lower()):
                add("hanzi", h["subject"])

    return out


if __name__ == "__main__":
    for c in list_cards():
        rel = find_related(c)
        print(f"{c['type']}/{c['subject']} → {len(rel)} related: " +
              ", ".join(f"{r['type']}/{r['subject']}" for r in rel))
