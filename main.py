"""Interactive Windows CMD entry point for the YouTube downloader."""

from __future__ import annotations

import sys
import subprocess
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
VENV_PYTHON = PROJECT_ROOT / ".venv" / "Scripts" / "python.exe"


def _relaunch_in_project_venv() -> None:
    """Use this project's dependencies even when started from another Python."""
    if not VENV_PYTHON.is_file():
        return
    try:
        if Path(sys.executable).resolve() == VENV_PYTHON.resolve():
            return
    except OSError:
        pass
    result = subprocess.call([str(VENV_PYTHON), str(Path(__file__).resolve()), *sys.argv[1:]], cwd=PROJECT_ROOT)
    raise SystemExit(result)


if __name__ == "__main__":
    _relaunch_in_project_venv()
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    from src.cli import run

    try:
        run()
    except KeyboardInterrupt:
        print("\nOperação cancelada. Até logo!")
        sys.exit(0)
