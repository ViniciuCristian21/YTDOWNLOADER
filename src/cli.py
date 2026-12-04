"""Interactive CMD menu."""

from __future__ import annotations

import os
import subprocess
from pathlib import Path

from .dependencies import check_python_version, check_yt_dlp, find_ffmpeg
from .downloader import DownloadProblem, download
from .file_manager import ensure_download_dirs
from .updater import update_yt_dlp
from .validator import is_valid_youtube_url


def _print_menu() -> None:
    print("\n" + "=" * 40)
    print("          YOUTUBE DOWNLOADER")
    print("=" * 40)
    print("[1] Baixar vídeo (até 1080p)")
    print("[2] Baixar áudio (MP3)")
    print("[3] Atualizar yt-dlp")
    print("[4] Abrir pasta de downloads")
    print("[5] Sair")


def _request_url() -> str | None:
    url = input("Cole o link do YouTube: ").strip()
    if not is_valid_youtube_url(url):
        print("Link inválido. Informe um link válido de vídeo do YouTube.")
        return None
    return url


def _run_download(kind: str) -> None:
    url = _request_url()
    if not url:
        return
    quality = None
    if kind == "audio":
        quality = input("Qualidade MP3 [128/192/320] (padrão 192): ").strip() or "192"
        if quality not in {"128", "192", "320"}:
            print("Qualidade inválida. Escolha 128, 192 ou 320 kbps.")
            return
    print("Link validado. Consultando informações do vídeo...")
    if not find_ffmpeg():
        print("FFmpeg não encontrado no PATH. Instale-o antes de baixar áudio ou combinar vídeo e áudio.")
        return
    try:
        download(url, kind, quality)
    except DownloadProblem as exc:
        print(f"Erro: {exc}")
    except Exception as exc:
        print(f"Erro inesperado: {exc}")


def run() -> None:
    check_python_version()
    try:
        version = check_yt_dlp()
        print(f"yt-dlp {version}")
    except RuntimeError as exc:
        print(f"Aviso: {exc}")
    try:
        ensure_download_dirs()
    except OSError as exc:
        print(f"Não foi possível criar as pastas de downloads: {exc}")

    while True:
        _print_menu()
        choice = input("\nSelecione uma opção: ").strip()
        if choice == "1":
            _run_download("video")
        elif choice == "2":
            _run_download("audio")
        elif choice == "3":
            print("Atualizando yt-dlp...")
            try:
                result = update_yt_dlp()
                print("yt-dlp atualizado com sucesso." if result.returncode == 0 else "Falha ao atualizar yt-dlp. Confira sua conexão e as mensagens acima.")
            except OSError as exc:
                print(f"Não foi possível iniciar a atualização: {exc}")
        elif choice == "4":
            videos, _ = ensure_download_dirs()
            downloads = videos.parent.resolve()
            try:
                os.startfile(str(downloads))
            except (AttributeError, OSError):
                try:
                    subprocess.Popen(["explorer", str(downloads)])
                except OSError as exc:
                    print(f"Não foi possível abrir {downloads}: {exc}")
        elif choice == "5":
            print("Até logo!")
            return
        else:
            print("Opção inválida. Escolha uma opção de 1 a 5.")
        input("\nPressione Enter para voltar ao menu...")
