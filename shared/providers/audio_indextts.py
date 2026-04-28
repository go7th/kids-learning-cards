"""Local audio provider: IndexTTS-2 HTTP API (voice cloning).

Configuration via environment variables (no hardcoded paths):

  INDEXTTS_REF_AUDIO_ZH   path to a Chinese reference WAV (5-10s, single speaker)
  INDEXTTS_REF_AUDIO_EN   path to an English reference WAV (optional; falls back to ZH)
  INDEXTTS_API_URL        HTTP endpoint, default http://127.0.0.1:9876/tts
  INDEXTTS_REPO_DIR       only used in error messages to remind you of the install path

Start the service first:
    cd $INDEXTTS_REPO_DIR
    .venv/bin/python /path/to/indextts_api.py --port 9876
"""
from __future__ import annotations

import os
from pathlib import Path

import requests

NAME = "indextts"

URL = os.environ.get("INDEXTTS_API_URL", "http://127.0.0.1:9876/tts")
HEALTH_URL = URL.rsplit("/", 1)[0] + "/health"


def _default_ref(lang: str) -> str | None:
    """Read INDEXTTS_REF_AUDIO_<LANG> env var, falling back from EN to ZH."""
    key = f"INDEXTTS_REF_AUDIO_{lang.upper()}"
    if v := os.environ.get(key):
        return v
    if lang == "en":
        return os.environ.get("INDEXTTS_REF_AUDIO_ZH")
    return None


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
    ref_path = ref_audio or _default_ref(lang)
    if not ref_path:
        raise RuntimeError(
            f"No reference audio configured. Set the environment variable "
            f"INDEXTTS_REF_AUDIO_{lang.upper()} to a path of a 5-10s WAV file "
            f"(single speaker, clean recording). See docs/HARDWARE.md."
        )
    ref = Path(ref_path)
    if not ref.exists():
        raise FileNotFoundError(f"Reference audio missing: {ref}")
    if not is_alive():
        repo_dir = os.environ.get("INDEXTTS_REPO_DIR", "<INDEXTTS_REPO_DIR>")
        raise RuntimeError(
            f"IndexTTS service not reachable at {URL}.\n"
            f"Start it with:\n"
            f"  cd {repo_dir}\n"
            f"  .venv/bin/python <path>/indextts_api.py --port 9876"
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
