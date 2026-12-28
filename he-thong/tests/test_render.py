"""Cách chạy: xem mục "Cách chạy" trong CLAUDE.md ở gốc dự án."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tap_van_nghe.config import ROOT, AppError, load_template
from tap_van_nghe.capture import capture
from tap_van_nghe.media import find_sources, fit_images_to_music, probe
from tap_van_nghe.render import render
from tap_van_nghe.script import apply_script, parse_script
from tap_van_nghe.styles import load_style

sys.stdout.reconfigure(encoding="utf-8")


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True)


class RenderTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.dir = Path(self._tmp.name) / "input"
        self.dir.mkdir()
        self.out = Path(self._tmp.name) / "out" / "kq.mp4"
        self.config = load_template("hoat-hinh-nhanh")

    def render(self, script=""):
        sources = find_sources(self.dir, 1.0)
        fit_images_to_music(sources)
        sources.clips = self.apply(script, sources.clips)
        render(sources, load_style("nhanh"), self.config, self.out)
        return sources, probe(self.out)

    def test_video_doc_co_tieng_va_anh(self):
        ffmpeg("-f", "lavfi", "-i", "testsrc=s=360x640:r=30:d=2", "-f", "lavfi", "-i", "sine=d=2",
               "-metadata", "location=+10.7-106.6/", str(self.dir / "2 múa.mp4"))
        ffmpeg("-f", "lavfi", "-i", "testsrc=s=640x480", "-frames:v", "1", str(self.dir / "10 ảnh.png"))
        sources, (duration, has_audio) = self.render()
        self.assertEqual([c.path.name for c in sources.clips], ["2 múa.mp4", "10 ảnh.png"])
        self.assertAlmostEqual(duration, 3.0, delta=0.15)
        self.assertTrue(has_audio)
        self.assertNotIn(b"+10.7", self.out.read_bytes())

    def apply(self, text, clips):
        path = Path(self._tmp.name) / "kich-ban.txt"
        path.write_text(text, encoding="utf-8")
        return apply_script(parse_script(path), clips)

    def test_kich_ban_va_chup_anh(self):
        ffmpeg("-f", "lavfi", "-i", "testsrc=s=640x360:r=10:d=25", str(self.dir / "a.mp4"))
        sources, (duration, _) = self.render("mau: x\na.mp4 | 0:20 - 0:22\n# ghi chú\na.mp4 | 0:01 - 0:02")
        self.assertEqual([c.start for c in sources.clips], [20, 1])
        self.assertAlmostEqual(duration, 3.0, delta=0.15)

        clips = find_sources(self.dir, 1.0).clips
        for bad in ("khong-co.mp4", "a.mp4 | 5", "a.mp4 | 0:05 - 0:02", "a.mp4 | 0:40 - 0:50"):
            with self.assertRaises(AppError, msg=bad):
                self.apply(bad, clips)

        folder = Path(self._tmp.name) / "capture"
        self.assertEqual(capture(clips, {"mau": load_style("nhanh")}, self.config, folder), 9)
        segments = sorted(p.name for p in (folder / "mau" / "01-a").iterdir())
        self.assertEqual(segments, ["giay-0000-0010", "giay-0010-0020", "giay-0020-0025"])

    def test_anh_chia_deu_theo_nhac(self):
        for name in ("a.jpg", "b.jpg"):
            ffmpeg("-f", "lavfi", "-i", "testsrc=s=640x360", "-frames:v", "1", str(self.dir / name))
        ffmpeg("-f", "lavfi", "-i", "sine=d=4", str(self.dir / "nhac.wav"))
        _, (duration, _) = self.render()
        self.assertAlmostEqual(duration, 4.0, delta=0.15)


class PrivacyTest(unittest.TestCase):
    def ignored(self, path: str) -> bool:
        return subprocess.run(["git", "check-ignore", "-q", "--no-index", path], cwd=ROOT).returncode == 0

    def test_media_khong_len_git(self):
        for path in ("01_INPUT/VIDEO/a.mp4", "01_INPUT/IMAGES/anh.jpg", "01_INPUT/AUDIO/nhac.mp3", "01_INPUT/ghi-chu.txt",
                     "03_PREVIEW/02_CAPTURE/RUN_001/anime-am/01-a/anh-1.jpg",
                     "03_PREVIEW/02_CAPTURE/BAN_NHAP/van-nghe.mp4", "04_OUTPUT/van-nghe.mp4"):
            self.assertTrue(self.ignored(path), path)
        self.assertFalse(self.ignored("03_PREVIEW/01_TEMPLATE/anime-am.toml"))


if __name__ == "__main__":
    unittest.main()
