"""Image generation dispatcher: local (mflux) or cloud (pollinations / zhipu).

Provider selection priority:
  1. `provider` arg passed to generate()
  2. env var IMAGE_PROVIDER
  3. default: "mflux" (local)

Available providers:
  - mflux         local, FLUX.1-schnell on Apple MLX (~30s/img on M-series)
  - pollinations  cloud free, no API key
  - zhipu         cloud, requires ZHIPU_API_KEY (free credits at open.bigmodel.cn)

Usage:
    from image_generator import generate
    generate("a red apple", "out/apple.png")                       # default mflux
    generate("a red apple", "out/apple.png", provider="zhipu")     # cloud zhipu
    IMAGE_PROVIDER=pollinations python script.py                   # via env
"""
from __future__ import annotations

import os
from pathlib import Path

from providers import image_mflux, image_pollinations, image_zhipu

PROVIDERS = {
    image_mflux.NAME: image_mflux,
    image_pollinations.NAME: image_pollinations,
    image_zhipu.NAME: image_zhipu,
}

STYLE_PREFIX = (
    "soft watercolor children book illustration, "
    "warm pastel colors, rounded shapes, "
    "friendly cartoon style, white background, "
    "simple clean composition"
)


def generate(
    subject: str,
    output_path: str | Path,
    *,
    provider: str | None = None,
    seed: int = 42,
    steps: int = 4,
    size: int = 512,
    quantize: int = 8,
    overwrite: bool = False,
    **kwargs,
) -> Path:
    """Generate one illustration. Style prefix is appended automatically."""
    output_path = Path(output_path)
    if output_path.exists() and not overwrite:
        return output_path

    output_path.parent.mkdir(parents=True, exist_ok=True)

    name = provider or os.environ.get("IMAGE_PROVIDER", image_mflux.NAME)
    if name not in PROVIDERS:
        raise ValueError(f"Unknown image provider: {name}. Available: {list(PROVIDERS)}")

    prompt = f"{subject}, {STYLE_PREFIX}"
    return PROVIDERS[name].generate(
        prompt=prompt,
        output_path=output_path,
        seed=seed,
        steps=steps,
        size=size,
        quantize=quantize,
        **kwargs,
    )


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python image_generator.py <subject> <output.png> [provider] [seed]")
        print(f"Providers: {', '.join(PROVIDERS)}")
        sys.exit(1)
    p = sys.argv[3] if len(sys.argv) > 3 else None
    s = int(sys.argv[4]) if len(sys.argv) > 4 else 42
    out = generate(sys.argv[1], sys.argv[2], provider=p, seed=s)
    print(f"Saved: {out}")
