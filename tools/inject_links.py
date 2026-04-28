"""Inject/update "相关卡片" section in each card's HTML.

Idempotent: re-runnable. Inserts a marked block; subsequent runs replace it.

Usage:
    python tools/inject_links.py                 # all cards
    python tools/inject_links.py --type hanzi    # filter
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))

from db import list_cards  # noqa: E402
from cross_links import find_related  # noqa: E402

MARK_START = "<!-- AUTO-CROSS-LINKS-START -->"
MARK_END = "<!-- AUTO-CROSS-LINKS-END -->"

EMPTY_BLOCK = (
    f"{MARK_START}\n"
    "  <!-- no related cards yet -->\n"
    f"  {MARK_END}"
)


def build_block(related: list[dict]) -> str:
    if not related:
        return EMPTY_BLOCK
    pills = []
    for r in related:
        pills.append(
            f'    <a href="{r["href"]}" '
            f'style="background:var(--soft);color:var(--accent);padding:8px 12px;'
            f'border-radius:12px;font-size:13px;font-weight:700;text-decoration:none;">'
            f'{r["label"]} {r["subject"]}</a>'
        )
    return (
        f"{MARK_START}\n"
        '  <div class="module">\n'
        '    <div class="module-title">🔗 相关卡片</div>\n'
        '    <div style="display:flex;flex-wrap:wrap;gap:8px;">\n'
        + "\n".join(pills) + "\n"
        '    </div>\n'
        '  </div>\n'
        f"  {MARK_END}"
    )


def inject(html_path: Path, related: list[dict]) -> bool:
    """Inject or replace the cross-links block. Returns True if file changed."""
    content = html_path.read_text(encoding="utf-8")
    block = build_block(related)

    if MARK_START in content and MARK_END in content:
        start = content.index(MARK_START)
        end = content.index(MARK_END) + len(MARK_END)
        new = content[:start] + block + content[end:]
    else:
        # Insert just before the </div></body> at the end
        # Find the last "</div>" that closes the .card container
        # Strategy: find "<script>" and back up to the </div> right before it
        script_idx = content.rfind("<script>")
        if script_idx < 0:
            # fallback: insert before </body>
            body_idx = content.rfind("</body>")
            if body_idx < 0:
                return False
            new = content[:body_idx] + block + "\n" + content[body_idx:]
        else:
            # find last </div> before <script>
            close_div = content.rfind("</div>", 0, script_idx)
            if close_div < 0:
                return False
            new = content[:close_div] + block + "\n" + content[close_div:]

    if new != content:
        html_path.write_text(new, encoding="utf-8")
        return True
    return False


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", help="Filter by card type")
    args = ap.parse_args()

    cards = list_cards(type=args.type)
    changed = 0
    for c in cards:
        html = ROOT / c["html_path"]
        if not html.exists():
            print(f"  ⚠  missing {html}")
            continue
        rel = find_related(c)
        if inject(html, rel):
            changed += 1
            print(f"  ✓  {c['type']}/{c['subject']} ({len(rel)} links)")
        else:
            print(f"  -  {c['type']}/{c['subject']} (no change)")
    print(f"Updated {changed}/{len(cards)} cards.")


if __name__ == "__main__":
    main()
