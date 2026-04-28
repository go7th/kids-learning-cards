"""Export card HTML files to PDF using headless Chrome.

Output goes to `exports/<type>/<subject>.pdf`. Existing PDFs are skipped unless
--force is passed. Inject print-friendly rules at render time (hides audio
buttons and back-link, since those don't make sense on paper).

Usage:
    python tools/export_pdf.py                         # all cards
    python tools/export_pdf.py --type hanzi            # one type
    python tools/export_pdf.py --type word --subject 苹果
    python tools/export_pdf.py --force                 # re-render
"""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))

from db import list_cards  # noqa: E402

CHROME_PATH = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

PRINT_CSS = """
<style id="print-css">
@media print {
  body { background: #fff !important; padding: 0 !important; }
  .card { box-shadow: none !important; max-width: 100% !important; }
  .nav, .btn-row, audio, .question { display: none !important; }
  a { color: inherit !important; text-decoration: none !important; }
  /* Hide audio playback module entirely (no use on paper) */
  .module-title { break-after: avoid; }
  .module { break-inside: avoid; }
}
</style>
"""


def export_one(html_path: Path, pdf_path: Path) -> bool:
    """Render html_path to pdf_path. Returns True if rendered."""
    if not html_path.exists():
        print(f"  ⚠  missing: {html_path}")
        return False

    pdf_path.parent.mkdir(parents=True, exist_ok=True)

    # Inject print CSS into a temp copy of the HTML so the source stays clean.
    content = html_path.read_text(encoding="utf-8")
    if "id=\"print-css\"" not in content:
        injected = content.replace("</head>", PRINT_CSS + "</head>", 1)
    else:
        injected = content

    with tempfile.NamedTemporaryFile(
        suffix=".html", delete=False, dir=html_path.parent, mode="w", encoding="utf-8"
    ) as tmp:
        tmp.write(injected)
        tmp_path = Path(tmp.name)

    try:
        cmd = [
            CHROME_PATH,
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={pdf_path}",
            tmp_path.as_uri(),
        ]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if result.returncode != 0:
            print(f"  ✗  chrome failed: {result.stderr[-200:]}")
            return False
        return pdf_path.exists() and pdf_path.stat().st_size > 1000
    finally:
        tmp_path.unlink(missing_ok=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--type", help="Filter by card type")
    ap.add_argument("--subject", help="Filter by subject (requires --type)")
    ap.add_argument("--force", action="store_true", help="Re-render even if exists")
    args = ap.parse_args()

    if not Path(CHROME_PATH).exists():
        print(f"Error: Chrome not found at {CHROME_PATH}")
        print("Install Google Chrome or edit CHROME_PATH in this script.")
        sys.exit(1)

    cards = list_cards(type=args.type)
    if args.subject:
        cards = [c for c in cards if c["subject"] == args.subject]
    if not cards:
        print("No cards matched.")
        return

    exports_dir = ROOT / "exports"
    ok = skipped = failed = 0
    for c in cards:
        html_path = ROOT / c["html_path"]
        pdf_path = exports_dir / c["type"] / f"{c['subject']}.pdf"
        if pdf_path.exists() and not args.force:
            print(f"  -  {c['type']}/{c['subject']} (skip, already exported)")
            skipped += 1
            continue
        if export_one(html_path, pdf_path):
            size_kb = pdf_path.stat().st_size // 1024
            print(f"  ✓  {c['type']}/{c['subject']} → {pdf_path.relative_to(ROOT)} ({size_kb} KB)")
            ok += 1
        else:
            failed += 1
    print(f"\nDone: {ok} exported, {skipped} skipped, {failed} failed")


if __name__ == "__main__":
    main()
