"""Download directory setup and safe output naming."""

from __future__ import annotations

import re
from pathlib import Path


INVALID_WINDOWS_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
RESERVED_WINDOWS_NAMES = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def sanitize_filename(name: str, replacement: str = "_") -> str:
    cleaned = INVALID_WINDOWS_CHARS.sub(replacement, name).strip().rstrip(".")
    cleaned = re.sub(r"\s+", " ", cleaned)
    if not cleaned:
        cleaned = "video"
    if cleaned.split(".", 1)[0].upper() in RESERVED_WINDOWS_NAMES:
        cleaned = f"_{cleaned}"
    return cleaned[:180]


def ensure_download_dirs(root: Path | str | None = None) -> tuple[Path, Path]:
    base = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    videos = base / "Downloads" / "Videos"
    mp3 = base / "Downloads" / "MP3"
    videos.mkdir(parents=True, exist_ok=True)
    mp3.mkdir(parents=True, exist_ok=True)
    return videos, mp3


def output_template(folder: Path, video_id: str) -> str:
    """Use the original title while adding the ID to avoid title collisions."""
    return str(folder / f"%(title).180B [{video_id}].%(ext)s")
