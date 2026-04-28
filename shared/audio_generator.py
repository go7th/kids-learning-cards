"""Audio generation dispatcher: local (IndexTTS-2) or cloud (edge-tts).

Provider selection priority:
  1. `provider` arg passed to generate()
  2. env var AUDIO_PROVIDER
  3. default: "indextts" (local)

Available providers:
  - indextts  local, voice-cloned IndexTTS-2 (HTTP server at :9876)
  - edge      cloud free, Microsoft Edge TTS, no API key

Usage:
    from audio_generator import generate
    generate("Hello", "out/h.wav")                                 # default indextts
    generate("你好", "out/h.wav", provider="edge", lang="zh")      # cloud edge
    AUDIO_PROVIDER=edge python script.py                           # via env
"""
from __future__ import annotations

import os
from pathlib import Path

from providers import audio_edge, audio_indextts

PROVIDERS = {
    audio_indextts.NAME: audio_indextts,
    audio_edge.NAME: audio_edge,
}


def generate(
    text: str,
    output_path: str | Path,
    *,
    provider: str | None = None,
    lang: str = "zh",
    ref_audio: str | Path | None = None,
    voice: str | None = None,
    overwrite: bool = False,
    **kwargs,
) -> Path:
    """Synthesize audio.

    Args:
        text: text to speak.
        output_path: target file (.wav recommended; edge-tts also supports .mp3).
        provider: 'indextts' or 'edge'. None → env var → default 'indextts'.
        lang: 'en' or 'zh'. Used to pick default voice/reference per provider.
        ref_audio: only for indextts (voice cloning).
        voice: only for edge-tts (voice id like 'zh-CN-XiaoxiaoNeural').
        overwrite: if False and file exists, skip generation.
    """
    output_path = Path(output_path)
    if output_path.exists() and not overwrite:
        return output_path

    output_path.parent.mkdir(parents=True, exist_ok=True)

    name = provider or os.environ.get("AUDIO_PROVIDER", audio_indextts.NAME)
    if name not in PROVIDERS:
        raise ValueError(f"Unknown audio provider: {name}. Available: {list(PROVIDERS)}")

    return PROVIDERS[name].generate(
        text=text,
        output_path=output_path,
        lang=lang,
        ref_audio=ref_audio,
        voice=voice,
        **kwargs,
    )


# Back-compat alias
def is_service_alive(timeout: float = 1.0) -> bool:
    return audio_indextts.is_alive(timeout)


if __name__ == "__main__":
    import sys
    if len(sys.argv) < 3:
        print("Usage: python audio_generator.py <text> <out.wav> [provider] [lang] [ref_or_voice]")
        print(f"Providers: {', '.join(PROVIDERS)}")
        sys.exit(1)
    p = sys.argv[3] if len(sys.argv) > 3 else None
    lang = sys.argv[4] if len(sys.argv) > 4 else "zh"
    extra = sys.argv[5] if len(sys.argv) > 5 else None
    kw = {}
    if extra:
        kw["voice" if p == "edge" else "ref_audio"] = extra
    out = generate(sys.argv[1], sys.argv[2], provider=p, lang=lang, **kw)
    print(f"Saved: {out}")
