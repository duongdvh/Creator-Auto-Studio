"""Local-only configuration. Runtime data is never placed in the source tree by default."""
import os
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("CREATOR_STUDIO_DATA") or
            (Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "CreatorAutoStudio")).resolve()
PLATFORMS = {
    "youtube": "https://studio.youtube.com/",
    "facebook": "https://www.facebook.com/reels/create/",
    "tiktok": "https://www.tiktok.com/upload",
}
DEFAULTS = {"language": "vi", "default_time": "07:00", "jitter_max": 15,
            "open_upload": False, "channels": {p: {"label": "", "mode": "quick"} for p in PLATFORMS}}
SECRET_NAMES = ("openai", "gemini", "anthropic", "youtube", "facebook", "tiktok")

