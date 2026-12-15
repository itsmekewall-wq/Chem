from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
FPS = 30
VIDEO_FORMAT = "mp4"

DEFAULT_LANGUAGE = "English"
DEFAULT_DURATION = 90
TARGET_AUDIENCE = "NEB Class 12 Chemistry"
PROJECT_NAME = "NEB Chemistry Video Generator"
