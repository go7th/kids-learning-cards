"""Local audio provider: IndexTTS-2 HTTP API (voice cloning)."""
from __future__ import annotations

from pathlib import Path

import requests

NAME = "indextts"
URL = "http://127.0.0.1:9876/tts"
HEALTH_URL = "http://127.0.0.1:9876/health"

# Default reference audio per language. Override via ref_audio.
DEFAULT_REFS = {
    "en": "/Users/gowork/Desktop/all/mywork/ArticleFlow/server/uploads/voice-samples/62091b52-5f76-4ab7-b7b8-57782735db10_f5ref_8s.wav",
    "zh": "/Users/gowork/Desktop/all/mywork/ArticleFlow/server/uploads/voice-samples/62091b52-5f76-4ab7-b7b8-57782735db10_f5ref_8s.wav",
}


def is_alive(timeout: float = 1.0) -> bool:
    try:
        return requests.get(HEALTH_URL, timeout=timeout).status_code == 200
    except requests.RequestException:
        return False


def generate(
    text: str,
    output_path: Path,
    *,
    lang: str = "zh",
    ref_audio: str | Path | None = None,
    timeout: int = 300,
    **_: object,
) -> Path:
    ref = Path(ref_audio) if ref_audio else Path(DEFAULT_REFS[lang])
    if not ref.exists():
        raise FileNotFoundError(f"Reference audio missing: {ref}")
    if not is_alive():
        raise RuntimeError(
            "IndexTTS service not at 127.0.0.1:9876. Start with: "
            "cd /Users/gowork/Desktop/all/software/index-tts && "
            ".venv/bin/python /Users/gowork/Desktop/all/mywork/ArticleFlow/server/scripts/indextts_api.py --port 9876"
        )
    with ref.open("rb") as f:
        files = {"audio": (ref.name, f, "audio/wav")}
        r = requests.post(URL, data={"text": text}, files=files, timeout=timeout)
    if r.status_code != 200:
        raise RuntimeError(f"IndexTTS {r.status_code}: {r.text[:200]}")
    if r.headers.get("Content-Type", "").startswith("application/json"):
        raise RuntimeError(f"IndexTTS error: {r.text[:300]}")
    output_path.write_bytes(r.content)
    return output_path
