"""Cloud audio provider: Microsoft Edge TTS (free, no API key).

Uses Edge browser's online TTS, no key required.
Voices reference: https://learn.microsoft.com/en-us/azure/ai-services/speech-service/language-support
"""
from __future__ import annotations

import asyncio
import subprocess
from pathlib import Path

NAME = "edge"

# Curated kid-friendly voices (warm, clear, slow-paced)
VOICES = {
    "en": "en-US-JennyNeural",         # warm female teacher
    "en_male": "en-US-GuyNeural",
    "en_uk": "en-GB-SoniaNeural",
    "zh": "zh-CN-XiaoxiaoNeural",      # warm female
    "zh_male": "zh-CN-YunxiNeural",
    "zh_kid": "zh-CN-XiaoyiNeural",    # gentle, kid-like
}


async def _aiogen(text: str, voice: str, output: Path, rate: str = "-10%") -> None:
    import edge_tts  # imported lazily so the rest of the module works without it
    communicate = edge_tts.Communicate(text, voice, rate=rate)
    await communicate.save(str(output))


def generate(
    text: str,
    output_path: Path,
    *,
    lang: str = "zh",
    voice: str | None = None,
    rate: str = "-10%",  # slower for kids
    **_: object,
) -> Path:
    v = voice or VOICES.get(lang, VOICES["en"])
    # Edge TTS outputs mp3 by default; if user wants .wav, transcode via ffmpeg
    if output_path.suffix.lower() == ".wav":
        tmp_mp3 = output_path.with_suffix(".mp3")
        asyncio.run(_aiogen(text, v, tmp_mp3, rate=rate))
        subprocess.run(
            ["ffmpeg", "-y", "-i", str(tmp_mp3), "-ar", "22050", "-ac", "1", str(output_path)],
            capture_output=True, check=True,
        )
        tmp_mp3.unlink(missing_ok=True)
    else:
        asyncio.run(_aiogen(text, v, output_path, rate=rate))
    return output_path
