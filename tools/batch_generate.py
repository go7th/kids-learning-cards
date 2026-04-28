"""Batch card generator.

Reads card definitions from YAML, generates assets (image + audio), renders
HTML via Jinja2, registers in DB, refreshes cross-links and index.

YAML schema (per card type):
  type: english|hanzi|word|pinyin|number
  subject: apple
  age_band: 5-7
  ...type-specific fields...
  image:
    prompt: "a single red apple"
    seed: 42
    provider: mflux  # optional override
  audio:
    word: apple
    phrase: a red apple
    sentence: I eat a red apple.
  audio_provider: indextts  # optional override
  audio_lang: en             # 'en' or 'zh'

Usage:
  python tools/batch_generate.py cards/english/apple.yaml
  python tools/batch_generate.py cards/english/*.yaml
  python tools/batch_generate.py --all                # all yamls under cards/
  python tools/batch_generate.py --type english --all
  python tools/batch_generate.py --image-provider zhipu cards/english/cat.yaml
"""
from __future__ import annotations

import argparse
import glob
import os
import sys
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "shared"))

from db import register  # noqa: E402
from image_generator import generate as gen_image  # noqa: E402
from audio_generator import generate as gen_audio  # noqa: E402

TEMPLATES_DIR = ROOT / "templates"
CARDS_DIR = ROOT / "cards"

env = Environment(
    loader=FileSystemLoader(str(TEMPLATES_DIR)),
    autoescape=select_autoescape(default_for_string=False),  # we write trusted HTML
    trim_blocks=True,
    lstrip_blocks=True,
)


def output_dir_for(card_type: str) -> Path:
    return ROOT / f"{card_type}-card" / "output"


def load_yaml(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if not isinstance(data, dict):
        raise ValueError(f"YAML root must be mapping in {path}")
    if "type" not in data or "subject" not in data:
        raise ValueError(f"Missing 'type' or 'subject' in {path}")
    return data


def gen_assets(card: dict, force: bool, image_provider: str | None, audio_provider: str | None) -> dict:
    """Ensure image + audio files exist. Returns paths dict for the template."""
    out_dir = output_dir_for(card["type"])
    audio_dir = out_dir / "audio"
    out_dir.mkdir(parents=True, exist_ok=True)
    audio_dir.mkdir(parents=True, exist_ok=True)

    paths = {"image_path": None, "audio_files": {}}

    # Image
    img_cfg = card.get("image") or {}
    if img_cfg and img_cfg.get("prompt"):
        suffix = img_cfg.get("ext", "png")
        img_out = out_dir / f"{card['subject']}.{suffix}"
        gen_image(
            img_cfg["prompt"],
            img_out,
            provider=image_provider or img_cfg.get("provider"),
            seed=img_cfg.get("seed", abs(hash(card["subject"])) % 10000),
            steps=img_cfg.get("steps", 4),
            size=img_cfg.get("size", 512),
            overwrite=force,
        )
        paths["image_path"] = img_out.name  # relative to HTML

    # Audio — namespace per subject to avoid collisions across cards
    audio_lang = card.get("audio_lang", "en")
    subject_audio_dir = audio_dir / card["subject"]
    if (card.get("audio") or {}):
        subject_audio_dir.mkdir(parents=True, exist_ok=True)
    for key, text in (card.get("audio") or {}).items():
        if not text:
            continue
        a_out = subject_audio_dir / f"{key}.wav"
        gen_audio(
            text, a_out,
            provider=audio_provider or card.get("audio_provider"),
            lang=audio_lang,
            ref_audio=card.get("ref_audio"),
            voice=card.get("voice"),
            overwrite=force,
        )
        paths["audio_files"][key] = f"audio/{card['subject']}/{key}.wav"

    return paths


def render(card: dict, paths: dict) -> str:
    template_name = f"{card['type']}.html.j2"
    template = env.get_template(template_name)
    return template.render(card=card, paths=paths)


def register_card(card: dict, html_path: Path, paths: dict) -> None:
    image_path = None
    if paths.get("image_path"):
        image_path = html_path.parent / paths["image_path"]
    audio_dir = html_path.parent / "audio" if paths.get("audio_files") else None
    register(
        type=card["type"], subject=card["subject"], age_band=card.get("age_band"),
        html_path=html_path, image_path=image_path, audio_dir=audio_dir,
        metadata=card.get("metadata") or card,
    )


def process_one(yaml_path: Path, *, force: bool, image_provider: str | None, audio_provider: str | None) -> Path:
    card = load_yaml(yaml_path)
    print(f"[{card['type']}/{card['subject']}] {yaml_path}")
    paths = gen_assets(card, force, image_provider, audio_provider)
    html = render(card, paths)
    out_dir = output_dir_for(card["type"])
    html_path = out_dir / f"{card['subject']}.html"
    html_path.write_text(html, encoding="utf-8")
    register_card(card, html_path, paths)
    print(f"  → {html_path.relative_to(ROOT)}")
    return html_path


def gather_yaml_files(args) -> list[Path]:
    if args.files:
        return [Path(f) for f in args.files]
    base = CARDS_DIR if not args.type else CARDS_DIR / args.type
    if args.all or args.type:
        return sorted(Path(p) for p in glob.glob(str(base / "**/*.yaml"), recursive=True))
    raise SystemExit("Provide YAML file(s), or --all, or --type <type>")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*", help="YAML file(s) to process")
    ap.add_argument("--all", action="store_true", help="Process all YAMLs under cards/")
    ap.add_argument("--type", help="Process all YAMLs under cards/<type>/")
    ap.add_argument("--force", action="store_true", help="Re-generate assets even if exist")
    ap.add_argument("--image-provider", choices=["mflux", "pollinations", "zhipu"])
    ap.add_argument("--audio-provider", choices=["indextts", "edge"])
    ap.add_argument("--no-postprocess", action="store_true",
                    help="Skip running inject_links + build_index after")
    args = ap.parse_args()

    if args.image_provider:
        os.environ["IMAGE_PROVIDER"] = args.image_provider
    if args.audio_provider:
        os.environ["AUDIO_PROVIDER"] = args.audio_provider

    yamls = gather_yaml_files(args)
    if not yamls:
        print("No YAML files found.")
        return

    for y in yamls:
        try:
            process_one(y, force=args.force, image_provider=args.image_provider,
                        audio_provider=args.audio_provider)
        except Exception as e:
            print(f"  ✗  {y}: {e}")

    if not args.no_postprocess:
        print("\n--- post-processing ---")
        import subprocess
        subprocess.run([sys.executable, str(ROOT / "tools" / "inject_links.py")], cwd=str(ROOT))
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_index.py")], cwd=str(ROOT))


if __name__ == "__main__":
    main()
