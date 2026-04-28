"""Cloud image provider: Pollinations.ai (free, no API key)."""
from __future__ import annotations

import urllib.parse
from pathlib import Path

import requests

NAME = "pollinations"
ENDPOINT = "https://image.pollinations.ai/prompt/{prompt}"


def generate(
    prompt: str,
    output_path: Path,
    *,
    seed: int = 42,
    size: int = 512,
    model: str = "flux",
    **_: object,
) -> Path:
    encoded = urllib.parse.quote(prompt)
    url = ENDPOINT.format(prompt=encoded)
    params = {"width": size, "height": size, "seed": seed, "model": model, "nologo": "true"}
    r = requests.get(url, params=params, timeout=180)
    if r.status_code != 200:
        raise RuntimeError(f"Pollinations returned {r.status_code}: {r.text[:200]}")
    output_path.write_bytes(r.content)
    return output_path
