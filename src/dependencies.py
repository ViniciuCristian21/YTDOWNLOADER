"""External binary and Python dependency checks."""

from __future__ import annotations

import shutil


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def find_ffprobe() -> str | None:
    return shutil.which("ffprobe")


def require_ffmpeg() -> str:
    executable = find_ffmpeg()
    if not executable:
        raise RuntimeError("FFmpeg não foi encontrado no PATH. Instale o FFmpeg e reinicie o CMD.")
    return executable


def check_python_version() -> None:
    import sys

    if sys.version_info < (3, 11):
        raise RuntimeError("Este programa requer Python 3.11 ou superior.")


def check_yt_dlp() -> str:
    try:
        import yt_dlp
    except ImportError as exc:
        raise RuntimeError("yt-dlp não está instalado. Execute run.bat ou instale requirements.txt no ambiente virtual do projeto.") from exc
    return yt_dlp.version.__version__
