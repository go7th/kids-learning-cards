"""Cloud image provider: 智谱 AI CogView (BigModel.cn).

Get API key from https://open.bigmodel.cn (free credits for new accounts).
Set env var: ZHIPU_API_KEY=<your-key>

Models:
  - cogview-3-flash : free tier, fast (default)
  - cogview-3-plus  : higher quality, paid
  - cogview-4       : latest, paid
"""
from __future__ import annotations

import os
from pathlib import Path

import requests

NAME = "zhipu"
ENDPOINT = "https://open.bigmodel.cn/api/paas/v4/images/generations"
DEFAULT_MODEL = "cogview-3-flash"


def generate(
    prompt: str,
    output_path: Path,
    *,
    size: int = 1024,
    model: str | None = None,
    api_key: str | None = None,
    **_: object,
) -> Path:
    api_key = api_key or os.environ.get("ZHIPU_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ZHIPU_API_KEY not set. Get a free key at https://open.bigmodel.cn "
            "and export ZHIPU_API_KEY=<your-key>"
        )

    # Zhipu only accepts specific sizes; clamp to nearest valid
    valid = [512, 768, 1024, 1440, 2048]
    actual = min(valid, key=lambda v: abs(v - size))

    payload = {
        "model": model or DEFAULT_MODEL,
        "prompt": prompt,
        "size": f"{actual}x{actual}",
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    r = requests.post(ENDPOINT, json=payload, headers=headers, timeout=120)
    if r.status_code != 200:
        raise RuntimeError(f"Zhipu API {r.status_code}: {r.text[:300]}")
    data = r.json()
    img_url = data["data"][0]["url"]
    img = requests.get(img_url, timeout=60)
    if img.status_code != 200:
        raise RuntimeError(f"Failed to download generated image: {img.status_code}")
    output_path.write_bytes(img.content)
    return output_path
