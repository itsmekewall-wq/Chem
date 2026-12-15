"""Generate Nepali narration with Gemini TTS.

Run from the repository root:
    python audio/generate_voiceover.py

Set GEMINI_API_KEY in the environment before running.
The source script and output paths can be overridden with command-line arguments.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from google import genai

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TEXT = ROOT / "content" / "scripts" / "esterification_nepali.txt"
DEFAULT_OUTPUT = ROOT / "audio" / "esterification_nepali_gemini.wav"

MODEL = "gemini-3.8-flash-tts"
VOICE = "Mako"
STYLE = (
    "Friendly, energetic, confident Nepali classroom teacher. "
    "Speak naturally and clearly in Nepali. Pronounce English chemistry "
    "terms accurately. Use natural pauses and emphasize important exam points. "
    "Avoid robotic or exaggerated delivery."
)


def generate_voiceover(text_path: Path, output_path: Path) -> None:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add your Google AI Studio API key "
            "as a Codespaces secret or environment variable; do not put it in code."
        )

    if not text_path.is_file():
        raise FileNotFoundError(f"Narration script not found: {text_path}")

    transcript = text_path.read_text(encoding="utf-8").strip()
    if not transcript:
        raise ValueError(f"Narration script is empty: {text_path}")

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL,
        contents=[
            {
                "role": "user",
                "parts": [
                    {
                        "text": transcript,
                        "speech_metadata": {"style": STYLE},
                    }
                ],
            }
        ],
        config={
            "response_modalities": ["AUDIO"],
            "speech_config": {
                "voice_config": {
                    "prebuilt_voice_config": {"voice_name": VOICE}
                }
            },
        },
    )

    audio_bytes = None
    for part in response.parts or []:
        if part.inline_data and part.inline_data.data:
            audio_bytes = part.inline_data.data
            break

    if not audio_bytes:
        raise RuntimeError(
            "Gemini returned no audio. Check the model, API access, quota, "
            "and the error details from Google AI Studio."
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(audio_bytes)
    print(f"Voiceover saved: {output_path}")
    print(f"Model: {MODEL} | Voice: {VOICE}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a Gemini TTS voiceover.")
    parser.add_argument("--text", type=Path, default=DEFAULT_TEXT,
                        help="UTF-8 narration text file.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Output WAV file.")
    args = parser.parse_args()

    try:
        generate_voiceover(args.text, args.output)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
