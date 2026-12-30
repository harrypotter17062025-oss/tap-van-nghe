"""Phim hoạt hình: kiểm bảng thời gian, từng cảnh và việc giữ tên riêng ngoài kho."""

import subprocess
import tomllib
import unittest
import xml.etree.ElementTree as ET

from tap_van_nghe.config import ROOT
from hoat_hinh.canh import SHOTS
from hoat_hinh.cau_hinh import FPS, HERE


class TimelineTest(unittest.TestCase):
    def test_canh_noi_lien_nhau(self):
        self.assertEqual(SHOTS[0][0], 0)
        for truoc, sau in zip(SHOTS, SHOTS[1:]):
            self.assertEqual(truoc[1], sau[0], sau[7])
            self.assertGreater(sau[1], sau[0])
        self.assertAlmostEqual(SHOTS[-1][1], 302.6)

    def test_cat_dung_phach(self):
        """Từ giây 30 cắt theo ô nhịp 2,5 giây; bridge tự do; sau đó theo lưới của điệp khúc cuối."""
        for bat_dau, *_, mo_ta in SHOTS:
            if 30 <= bat_dau <= 175:
                lech = (bat_dau - 30) % 2.5
            elif bat_dau >= 195.6:
                lech = (bat_dau - 195.603) % 2.5
            else:
                continue
            self.assertLess(min(lech, 2.5 - lech), 1 / FPS, mo_ta)

    def test_moi_canh_ve_duoc(self):
        for bat_dau, ket_thuc, nen, hinh, *_, mo_ta in SHOTS:
            for svg in (nen(), hinh(0, 0), hinh(ket_thuc - bat_dau, 1)):
                with self.subTest(mo_ta):
                    ET.fromstring(f"<svg>{svg}</svg>")


class PrivacyTest(unittest.TestCase):
    def test_ten_rieng_khong_len_git(self):
        self.assertEqual(subprocess.run(["git", "check-ignore", "-q", "--no-index", "he-thong/hoat_hinh/ten_rieng.toml"], cwd=ROOT).returncode, 0)

    def test_ma_nguon_khong_chua_ten_rieng(self):
        rieng = HERE / "ten_rieng.toml"
        if not rieng.exists():
            self.skipTest("máy này không có ten_rieng.toml")
        gia_tri = tomllib.loads(rieng.read_text(encoding="utf-8-sig")).values()
        ten = {t for v in gia_tri for t in (v if isinstance(v, list) else [v]) if len(t) >= 4}
        files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8").stdout.split("\n")
        for name in files:
            if name.endswith((".py", ".toml", ".txt", ".cmd")):
                noi_dung = (ROOT / name).read_text(encoding="utf-8").lower()
                for t in ten:
                    self.assertFalse(t.lower() in noi_dung, f"{name} chứa tên riêng")


if __name__ == "__main__":
    unittest.main()
