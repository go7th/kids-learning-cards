"""Local image provider: mflux (FLUX.1-schnell on Apple MLX)."""
from __future__ import annotations

import subprocess
from pathlib import Path

NAME = "mflux"


def generate(
    prompt: str,
    output_path: Path,
    *,
    seed: int = 42,
    steps: int = 4,
    size: int = 512,
    quantize: int = 8,
) -> Path:
    cmd = [
        "mflux-generate",
        "--model", "schnell",
        "--steps", str(steps),
        "--seed", str(seed),
        "--quantize", str(quantize),
        "--width", str(size),
        "--height", str(size),
        "--prompt", prompt,
        "--output", str(output_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(
            f"mflux-generate failed (exit {result.returncode}):\n"
            f"stdout: {result.stdout[-300:]}\n"
            f"stderr: {result.stderr[-300:]}"
        )
    return output_path
