"""Update yt-dlp installed through pip."""

from __future__ import annotations

import subprocess
import sys


def update_yt_dlp() -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "pip", "install", "--upgrade", "yt-dlp[default]", "yt-dlp-ejs"],
        check=False,
        text=True,
        encoding="utf-8",
    )
