from __future__ import annotations

import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path

from src.dependencies import check_python_version, check_yt_dlp, find_ffmpeg, require_ffmpeg
from src.downloader import AUDIO_FORMATS, VIDEO_FORMAT, DownloadProblem, download, select_video_height
from src.file_manager import ensure_download_dirs, output_template, sanitize_filename
from src.validator import extract_video_id, is_valid_youtube_url


VALID = "https://www.youtube.com/watch?v=abcdefghijk"


class ValidatorTests(unittest.TestCase):
    def test_valid_url_variants(self):
        for url in (VALID, "https://youtu.be/abcdefghijk", "https://youtube.com/shorts/abcdefghijk"):
            self.assertTrue(is_valid_youtube_url(url))
            self.assertEqual(extract_video_id(url), "abcdefghijk")

    def test_invalid_urls(self):
        for url in ("", "https://example.com/watch?v=abcdefghijk", "https://youtube.com/watch?v=bad", "javascript:alert(1)"):
            self.assertFalse(is_valid_youtube_url(url))


class FileManagerTests(unittest.TestCase):
    def test_safe_windows_names(self):
        self.assertEqual(sanitize_filename('a<b>c:"d/e\\f|g?*'), "a_b_c__d_e_f_g__")
        self.assertEqual(sanitize_filename("CON"), "_CON")

    def test_directories_and_template(self):
        with tempfile.TemporaryDirectory() as temp:
            videos, mp3 = ensure_download_dirs(temp)
            self.assertTrue(videos.is_dir())
            self.assertTrue(mp3.is_dir())
            self.assertIn("[abcdefghijk]", output_template(videos, "abcdefghijk"))


class DownloadPolicyTests(unittest.TestCase):
    def test_video_format_caps_height_and_prefers_mp4(self):
        self.assertIn("height<=1080", VIDEO_FORMAT)
        self.assertIn("ext=mp4", VIDEO_FORMAT)
        self.assertEqual(select_video_height([{"height": 2160}, {"height": 720}, {"height": 1080}]), 1080)
        self.assertIsNone(select_video_height([{"height": 1440}]))

    def test_audio_quality_options(self):
        self.assertEqual(set(AUDIO_FORMATS), {"128", "192", "320"})

    def test_invalid_link_fails_before_external_dependency(self):
        with self.assertRaises(DownloadProblem):
            download("https://example.com", "video")

    def test_private_video_error_is_readable(self):
        class FakeYDL:
            def __init__(self, options):
                pass

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def extract_info(self, url, download):
                raise RuntimeError("Private video")

        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(DownloadProblem, "privado ou restrito"):
                download(VALID, "video", root=temp, ydl_factory=FakeYDL)

    def test_no_real_download_and_mp3_configuration(self):
        class FakeYDL:
            def __init__(self, options):
                self.options = options

            def __enter__(self):
                return self

            def __exit__(self, *args):
                pass

            def extract_info(self, url, download):
                return {"title": "Example", "formats": [{"height": 720}]}

            def download(self, urls):
                self.options_seen = None

            def prepare_filename(self, info):
                return str(Path(self.options["outtmpl"].replace("%(title).180B", "Example" ).replace("%(ext)s", "webm")))

        with tempfile.TemporaryDirectory() as temp:
            captured = {}

            def factory(options):
                captured.update(options)
                return FakeYDL(options)

            result = download(VALID, "audio", "192", root=temp, ydl_factory=factory, ffmpeg_locator=lambda: "ffmpeg")
            self.assertEqual(captured["postprocessors"][0]["preferredcodec"], "mp3")
            self.assertEqual(captured["postprocessors"][0]["preferredquality"], "192")
            self.assertFalse(captured["overwrites"])
            self.assertIsNone(result)


class DependencyTests(unittest.TestCase):
    def test_python_version(self):
        check_python_version()

    def test_yt_dlp_dependency_check_is_actionable(self):
        try:
            version = check_yt_dlp()
            self.assertTrue(version)
        except RuntimeError as error:
            self.assertIn("yt-dlp", str(error))

    def test_ffmpeg_lookup_is_nonfatal(self):
        self.assertTrue(find_ffmpeg() is None or isinstance(find_ffmpeg(), str))

    def test_missing_ffmpeg_has_actionable_message(self):
        with patch("src.dependencies.find_ffmpeg", return_value=None):
            with self.assertRaisesRegex(RuntimeError, "PATH"):
                require_ffmpeg()


if __name__ == "__main__":
    unittest.main()
