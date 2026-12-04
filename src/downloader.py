"""yt-dlp download orchestration and user-facing error mapping."""

from __future__ import annotations

import shutil
import errno
from pathlib import Path
from typing import Any, Callable

from .dependencies import require_ffmpeg
from .file_manager import output_template
from .validator import extract_video_id

VIDEO_FORMAT = "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]"
AUDIO_FORMATS = {"128": "128", "192": "192", "320": "320"}


class DownloadProblem(Exception):
    """A readable download or environment error."""


def select_video_height(formats: list[dict[str, Any]], maximum: int = 1080) -> int | None:
    heights = [item.get("height") for item in formats if isinstance(item.get("height"), int) and item["height"] <= maximum]
    return max(heights) if heights else None


def _map_error(error: Exception) -> DownloadProblem:
    message = str(error)
    lowered = message.lower()
    if any(term in lowered for term in ("private video", "members-only", "sign in", "login required", "age-restricted")):
        friendly = "Vídeo privado ou restrito. Verifique as permissões e restrições de idade."
    elif any(term in lowered for term in ("video unavailable", "not available", "this video has been removed")):
        friendly = "Vídeo indisponível ou removido."
    elif getattr(error, "errno", None) == errno.ENOSPC or any(term in lowered for term in ("no space left", "disk full", "not enough space")):
        friendly = "Espaço em disco insuficiente para concluir o download."
    elif getattr(error, "errno", None) in {errno.EACCES, errno.EPERM} or any(term in lowered for term in ("permission denied", "access is denied")):
        friendly = "Sem permissão para gravar na pasta Downloads. Verifique as permissões."
    elif any(term in lowered for term in ("timed out", "connection", "network", "name or service not known")):
        friendly = "Falha de conexão. Verifique sua internet e tente novamente."
    else:
        friendly = f"Falha no download: {message}"
    return DownloadProblem(friendly)


def _progress_hook(status: dict[str, Any]) -> None:
    state = status.get("status")
    if state == "downloading":
        percent = status.get("_percent_str", "--%")
        speed = status.get("_speed_str", "velocidade desconhecida")
        eta = status.get("_eta_str", "ETA desconhecido")
        print(f"\rProgresso: {percent} | {speed} | restante: {eta}", end="", flush=True)
    elif state == "finished":
        print("\nDownload recebido; finalizando o arquivo...")


def download(url: str, kind: str, quality: str | None = None, *, root: Path | str | None = None,
             ydl_factory: Callable[..., Any] | None = None,
             ffmpeg_locator: Callable[[], str] = require_ffmpeg) -> Path | None:
    video_id = extract_video_id(url)
    if not video_id:
        raise DownloadProblem("Link inválido. Informe um link válido de vídeo do YouTube.")
    if kind not in {"video", "audio"}:
        raise ValueError("kind deve ser 'video' ou 'audio'.")
    if kind == "audio" and quality not in AUDIO_FORMATS:
        raise ValueError("Qualidade MP3 deve ser 128, 192 ou 320 kbps.")

    # Import lazily so validation and unit tests work without yt-dlp installed.
    if ydl_factory is None:
        try:
            import yt_dlp
        except ImportError as exc:
            raise DownloadProblem("yt-dlp não está instalado. Execute run.bat para preparar o ambiente do projeto.") from exc
        ydl_factory = yt_dlp.YoutubeDL

    if kind == "audio":
        ffmpeg_locator()

    base = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    folder = base / "Downloads" / ("Videos" if kind == "video" else "MP3")
    try:
        folder.mkdir(parents=True, exist_ok=True)
        if not shutil.disk_usage(folder).free:
            raise DownloadProblem("Espaço em disco insuficiente.")
    except OSError as exc:
        raise _map_error(exc) from exc

    options: dict[str, Any] = {
        "format": VIDEO_FORMAT if kind == "video" else "bestaudio/best",
        "outtmpl": output_template(folder, video_id),
        "noplaylist": True,
        "windowsfilenames": True,
        "overwrites": False,
        "continuedl": True,
        "progress_hooks": [_progress_hook],
        "quiet": True,
        "no_warnings": False,
        "retries": 3,
        "fragment_retries": 3,
    }
    if kind == "audio":
        options["postprocessors"] = [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": AUDIO_FORMATS[quality or "192"]}]
        options["keepvideo"] = False
    else:
        options["merge_output_format"] = "mp4"
        options["format_sort"] = ["res:1080", "ext:mp4:m4a"]
        options["max_filesize"] = None

    try:
        with ydl_factory(options) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get("title", "(título indisponível)")
            print(f"Vídeo identificado: {title}")
            if kind == "video":
                height = select_video_height(info.get("formats", []))
                print(f"Qualidade selecionada: até {height}p" if height else "Qualidade selecionada: melhor qualidade disponível até 1080p")
            else:
                print(f"Qualidade selecionada: MP3 {quality} kbps")
            ydl.download([url])
            prepared = ydl.prepare_filename(info)
            final = Path(prepared)
            if kind == "audio":
                final = final.with_suffix(".mp3")
            elif "dash" in str(info.get("format", "")).lower() or info.get("requested_formats"):
                final = final.with_suffix(".mp4")
            if final.exists():
                print(f"Download concluído: {final}")
                return final
            # Some postprocessors change the extension/container; locate the new file by title/id.
            matches = sorted(
                (item for item in folder.iterdir() if item.is_file() and f"[{video_id}]" in item.name),
                key=lambda item: item.stat().st_mtime,
                reverse=True,
            )
            if matches:
                print(f"Download concluído: {matches[0]}")
                return matches[0]
            print("Download concluído, mas não foi possível determinar o caminho final do arquivo.")
            return None
    except DownloadProblem:
        raise
    except OSError as exc:
        raise _map_error(exc) from exc
    except Exception as exc:
        raise _map_error(exc) from exc
