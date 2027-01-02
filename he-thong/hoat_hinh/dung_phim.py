"""Dựng hình: Chrome vẽ SVG, OpenCV phủ nét cọ và ghép lớp, ffmpeg mã hoá từng cảnh."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
from multiprocessing import Pool

import cv2
import numpy as np

from .cau_hinh import ANH_DIR, CLIP_DIR, FPS, NEN_DIR, AppError
from .anh_that import khung_anh_that, quet_co
from .canh import ANH_THAT, SHOTS, H, W, brush_texture, ease, g, paint
from .tai_nguyen import font_css

VE_MOI_GIAY = 10  # nhân vật được vẽ lại 10 lần mỗi giây, cho cảm giác vẽ tay
HOA_CANH = 6      # số khung hình hoà vào từ cảnh trước
CANH_TUA_DE = 19  # cảnh 20


class Trang:
    """Một trang Chrome dùng để chụp SVG thành ảnh có nền trong suốt."""

    def __enter__(self):
        try:
            from playwright.sync_api import Error, sync_playwright
        except ImportError as exc:
            raise AppError("Thiếu thư viện. Hãy chạy bằng 3-LAM-HOAT-HINH.cmd (uv run --group hoat-hinh ...).") from exc
        self._pw = sync_playwright().start()
        try:
            self._browser = self._pw.chromium.launch(channel="chrome")
        except Error:
            path = next((p for name in ("google-chrome", "chromium", "msedge") if (p := shutil.which(name))), None)
            if not path:
                self._pw.stop()
                raise AppError("Không mở được Google Chrome. Hãy cài Chrome rồi chạy lại.") from None
            self._browser = self._pw.chromium.launch(executable_path=path, args=["--no-sandbox"] if os.name != "nt" else [])
        self.page = self._browser.new_page(viewport={"width": W, "height": H})
        self.page.set_content(f"<style>{font_css()}*{{margin:0}}body{{background:transparent}}</style><div id=a></div>")
        self.page.evaluate("Promise.all([700,800,900].map(w=>document.fonts.load(w+' 40px Montserrat')))")
        return self

    def __exit__(self, *_):
        self._browser.close()
        self._pw.stop()

    def chup(self, svg: str, trong_suot: bool = True) -> np.ndarray:
        self.page.evaluate("x=>{document.getElementById('a').innerHTML=x}",
                           f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" style="display:block">{svg}</svg>')
        data = self.page.screenshot(type="png", omit_background=trong_suot)
        return cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_UNCHANGED if trong_suot else cv2.IMREAD_COLOR)


def _luu(path, image) -> None:
    path.write_bytes(cv2.imencode(".png", image)[1].tobytes())


def _doc(path) -> np.ndarray:
    return cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)


def _tua_de(t: float) -> str:
    sty = 'font-family="Montserrat" font-weight="900" text-anchor="middle" stroke-linejoin="round" paint-order="stroke"'
    chu = f'<text {sty} y="60" font-size="186" fill="#d8342b" stroke="#fff6dc" stroke-width="30">ĐI ĐỂ TRỞ VỀ</text>'
    return g(chu, 960, 300, .9 + .1 * ease(t / .5), 0, False, ease(t / .35))


def _loi_dan(txt: str) -> str:
    return (f'<text x="960" y="1012" font-family="Montserrat" font-weight="700" font-size="42" fill="#fffaf0" stroke="#4a2a1a" '
            f'stroke-width="9" stroke-linejoin="round" paint-order="stroke" text-anchor="middle">{txt}</text>')


def _chong(nen: np.ndarray, hinh: np.ndarray, van_co: np.ndarray | None = None) -> np.ndarray:
    if hinh.shape[2] == 3:  # Chrome bỏ kênh trong suốt khi cảnh kín hoàn toàn
        hinh = np.dstack([hinh, np.full(hinh.shape[:2], 255, np.uint8)])
    a = hinh[..., 3:].astype(np.float32) / 255
    c = hinh[..., :3].astype(np.float32)
    if van_co is not None:
        c = np.clip(c * van_co, 0, 255)
    return (nen * (1 - a) + c * a).astype(np.uint8)


def _nen(i: int, trang: Trang) -> np.ndarray:
    """Nền quét cọ mất vài giây nên được giữ lại; đổi hình nền thì tự quét lại."""
    svg = SHOTS[i][2]()
    path = NEN_DIR / f"{i + 1:03d}-{hashlib.sha1(svg.encode()).hexdigest()[:10]}.png"
    if not path.exists():
        _luu(path, paint(trang.chup(svg, False), i))
    return _doc(path)


def _phong(image: np.ndarray, u: float, a: float, b: float) -> np.ndarray:
    z = a + (b - a) * u
    return cv2.warpAffine(image, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H),
                          flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


class Canh:
    """Một cảnh đã nạp sẵn nền; khung(t) trả về hình tại giây t, chưa có lời dẫn và chưa hoà cảnh."""

    def __init__(self, i: int, trang: Trang, van_co: np.ndarray):
        self.i, self.trang, self.van_co = i, trang, van_co
        bat_dau, ket_thuc, _, self.hinh, self.zoom0, self.zoom1, self.loi, _ = SHOTS[i]
        self.dai = ket_thuc - bat_dau
        self.nen = _nen(i, trang)
        self.that, self.lop = None, None
        if i in ANH_THAT:
            ten, self.lop = ANH_THAT[i]
            self.that = khung_anh_that(ten, i, self.nen)
            # Hình chibi hiện trước, rồi nét cọ quét ra ảnh thật đúng phách.
            self.quet = 2.5 if i == len(SHOTS) - 1 else 1.25
        self._net, self._ve, self._tren = -1, None, None

    def khung(self, t: float) -> np.ndarray:
        net = int(t * VE_MOI_GIAY + 1e-6)
        tn = net / VE_MOI_GIAY
        p = 0.0 if self.that is None else min(1.0, max(0.0, (t - self.quet) / .8))
        if net != self._net:
            if p < 1:
                self._ve = _chong(self.nen, self.trang.chup(self.hinh(tn, tn / self.dai)), self.van_co)
            tren = _tua_de(tn) if self.i == CANH_TUA_DE else self.lop(tn, tn / self.dai) if self.lop and (p > 0 or self.that is None) else None
            self._tren = self.trang.chup(tren) if tren else None
            self._net = net
        u = t / self.dai
        if p < 1:
            ra = _phong(self._ve, u, self.zoom0, self.zoom1)
        if p > 0:
            that = _phong(self.that, u, self.zoom0, self.zoom1)
            m = quet_co(p) if p < 1 else None
            ra = that if m is None else (ra * (1 - m) + that * m).astype(np.uint8)
        if self._tren is not None:
            ra = _chong(ra, self._tren, self.van_co if self.lop else None)
        return ra


def ve_anh(i: int) -> None:
    """Một ảnh đại diện cho mỗi cảnh, dùng cho ảnh kịch bản và các tấm Polaroid cuối phim."""
    with Trang() as trang:
        canh = Canh(i, trang, brush_texture())
        canh.zoom0 = canh.zoom1 = 1
        _luu(ANH_DIR / f"{i + 1:03d}.png", canh.khung(canh.dai * .72))
    print(f"Ảnh {i + 1}/{len(SHOTS)}", flush=True)


def ve_clip(i: int) -> None:
    so_khung = round(SHOTS[i][1] * FPS) - round(SHOTS[i][0] * FPS)
    van_co = brush_texture()
    dich, tam = CLIP_DIR / f"{i + 1:03d}.mp4", CLIP_DIR / f"{i + 1:03d}.tmp.mp4"
    with Trang() as trang:
        canh = Canh(i, trang, van_co)
        phu_de = trang.chup(_loi_dan(canh.loi)) if canh.loi else None
        cu = Canh(i - 1, trang, van_co) if i else None
        truoc = cu.khung(cu.dai) if cu else None
        ffmpeg = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(tam)], stdin=subprocess.PIPE)
        for k in range(so_khung):
            t = k / FPS
            khung = canh.khung(t)
            if truoc is not None and k < HOA_CANH:
                p = (k + 1) / (HOA_CANH + 1)
                khung = cv2.addWeighted(truoc, 1 - p, khung, p, 0)
            if i == 0:
                khung = (khung * ease((t + .03) / 1.3)).astype(np.uint8)
            if i == len(SHOTS) - 1:
                khung = (khung * ease((canh.dai - t) / .5)).astype(np.uint8)
            if phu_de is not None:
                khung = _chong(khung, phu_de)
            ffmpeg.stdin.write(khung.tobytes())
        ffmpeg.stdin.close()
        if ffmpeg.wait():
            raise AppError(f"ffmpeg gặp lỗi ở cảnh {i + 1}.")
    os.replace(tam, dich)  # chỉ nhận clip đã xong, chạy lại không dính file dở
    print(f"Cảnh {i + 1}/{len(SHOTS)}", flush=True)


def chay(ham, cac_canh: list[int], luong: int) -> None:
    if luong <= 1:
        for i in cac_canh:
            ham(i)
        return
    with Pool(luong) as pool:
        pool.map(ham, cac_canh, 1)


def ghep(am_thanh, dich) -> None:
    thieu = [i + 1 for i in range(len(SHOTS)) if not (CLIP_DIR / f"{i + 1:03d}.mp4").exists()]
    if thieu:
        raise AppError(f"Chưa có cảnh: {', '.join(map(str, thieu))}. Chạy lệnh 'canh' trước.")
    danh_sach = CLIP_DIR / "danh-sach.txt"
    danh_sach.write_text("".join(f"file '{i + 1:03d}.mp4'\n" for i in range(len(SHOTS))), encoding="utf-8")
    nhe = dich.with_name(f"{dich.stem}-ban-nhe.mp4")
    for lenh in (["-f", "concat", "-safe", "0", "-i", str(danh_sach), "-i", str(am_thanh), "-map", "0:v", "-map", "1:a",
                  "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-map_metadata", "-1", "-movflags", "+faststart", str(dich)],
                 ["-i", str(dich), "-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-maxrate", "3000k", "-bufsize", "6000k",
                  "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-map_metadata", "-1", "-movflags", "+faststart", str(nhe)]):
        if subprocess.run(["ffmpeg", "-v", "error", "-y", "-nostdin", *lenh]).returncode:
            raise AppError("ffmpeg gặp lỗi khi ghép phim.")
    print(f"Bản nét: {dich}\nBản nhẹ: {nhe}")
