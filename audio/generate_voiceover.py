"""Generate a complete Nepali narration with Gemini text-to-speech.

Run from the repository root:
    ./venv/bin/python audio/generate_voiceover.py

Set GEMINI_API_KEY as a Codespaces secret/environment variable first.
"""
from __future__ import annotations

import argparse
import os
import re
import struct
import sys
from pathlib import Path

from google import genai
from google.genai import types

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEXT = ROOT / "content" / "scripts" / "esterification_nepali.txt"
DEFAULT_OUTPUT = ROOT / "audio" / "esterification_nepali_gemini.wav"

MODEL = "gemini-3.8-flash-tts"
VOICE = "Mako"
STYLE = (
    "Speak in natural, clear Nepali with a friendly, energetic and confident "
    "teacher-like delivery. Pronounce English chemistry terms accurately. "
    "Use natural pauses and emphasize important examination points. "
    "Avoid robotic or exaggerated delivery."
)


def wav_wrap(pcm: bytes, mime_type: str) -> bytes:
    """Wrap raw PCM audio returned by Gemini in a WAV container."""
    rate_match = re.search(r"rate=(\d+)", mime_type or "")
    rate = int(rate_match.group(1)) if rate_match else 24000
    bits_match = re.search(r"audio/L(\d+)", mime_type or "")
    bits = int(bits_match.group(1)) if bits_match else 16
    channels = 1
    block_align = channels * (bits // 8)
    byte_rate = rate * block_align
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + len(pcm), b"WAVE", b"fmt ", 16, 1,
        channels, rate, byte_rate, block_align, bits, b"data", len(pcm)
    )
    return header + pcm


def generate_voiceover(text_path: Path, output_path: Path) -> None:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not available in this terminal. "
            "Check the Codespaces secret and restart/reopen the Codespace."
        )
    if not text_path.is_file():
        raise FileNotFoundError(f"Narration script not found: {text_path}")

    transcript = text_path.read_text(encoding="utf-8").strip()
    if not transcript:
        raise ValueError(f"Narration script is empty: {text_path}")

    client = genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(api_version="v1beta"),
    )
    prompt = f"## Style instructions:\n{STYLE}\n\n## Transcript:\n{transcript}"
    config = types.GenerateContentConfig(
        temperature=1,
        response_modalities=["AUDIO"],
        speech_config=types.SpeechConfig(
            voice_config=types.VoiceConfig(
                prebuilt_voice_config=types.PrebuiltVoiceConfig(
                    voice_name=VOICE
                )
            )
        ),
    )

    audio_data = bytearray()
    mime_type = ""
    for chunk in client.models.generate_content_stream(
        model=MODEL,
        contents=[
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=prompt)],
            )
        ],
        config=config,
    ):
        if not chunk.parts:
            continue
        for part in chunk.parts:
            if part.inline_data and part.inline_data.data:
                audio_data.extend(part.inline_data.data)
                mime_type = part.inline_data.mime_type or mime_type
            elif part.text:
                print(part.text)

    if not audio_data:
        raise RuntimeError(
            "Gemini returned no audio. Check API access, model availability, "
            "quota/billing, and the terminal error above."
        )

    raw_audio = bytes(audio_data)
    if mime_type and "wav" in mime_type.lower():
        wav_data = raw_audio
    else:
        wav_data = wav_wrap(raw_audio, mime_type)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(wav_data)
    print(f"Voiceover saved: {output_path}")
    print(f"Model: {MODEL} | Voice: {VOICE} | MIME: {mime_type or 'unknown'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a Gemini TTS voiceover.")
    parser.add_argument("--text", type=Path, default=DEFAULT_TEXT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    try:
        generate_voiceover(args.text, args.output)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
