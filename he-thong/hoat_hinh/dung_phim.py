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
from .canh import SHOTS, H, W, brush_texture, ease, g, paint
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


def ve_anh(i: int) -> None:
    """Một ảnh đại diện cho mỗi cảnh, dùng cho ảnh kịch bản và các tấm Polaroid cuối phim."""
    bat_dau, ket_thuc, _, hinh, *_ = SHOTS[i]
    t = (ket_thuc - bat_dau) * .72
    with Trang() as trang:
        anh = _chong(_nen(i, trang), trang.chup(hinh(t, .72)), brush_texture())
        if i == CANH_TUA_DE:
            anh = _chong(anh, trang.chup(_tua_de(t)))
        _luu(ANH_DIR / f"{i + 1:03d}.png", anh)
    print(f"Ảnh {i + 1}/{len(SHOTS)}", flush=True)


def ve_clip(i: int) -> None:
    bat_dau, ket_thuc, _, hinh, zoom0, zoom1, loi, _ = SHOTS[i]
    dai = ket_thuc - bat_dau
    so_khung = round(ket_thuc * FPS) - round(bat_dau * FPS)
    van_co = brush_texture()
    dich, tam = CLIP_DIR / f"{i + 1:03d}.mp4", CLIP_DIR / f"{i + 1:03d}.tmp.mp4"
    with Trang() as trang:
        nen = _nen(i, trang)
        phu_de = trang.chup(_loi_dan(loi)) if loi else None
        truoc = None
        if i:
            q = SHOTS[i - 1]
            truoc = _phong(_chong(_nen(i - 1, trang), trang.chup(q[3](q[1] - q[0], 1)), van_co), 1, q[4], q[5])
        ffmpeg = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
             "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(tam)], stdin=subprocess.PIPE)
        net_cu, tua = -1, None
        for k in range(so_khung):
            t = k / FPS
            net = int(t * VE_MOI_GIAY + 1e-6)
            if net != net_cu:
                tn = net / VE_MOI_GIAY
                hien = _chong(nen, trang.chup(hinh(tn, tn / dai)), van_co)
                tua = trang.chup(_tua_de(tn)) if i == CANH_TUA_DE else None
                net_cu = net
            khung = _phong(hien, k / so_khung, zoom0, zoom1)
            if tua is not None:
                khung = _chong(khung, tua)
            if truoc is not None and k < HOA_CANH:
                p = (k + 1) / (HOA_CANH + 1)
                khung = cv2.addWeighted(truoc, 1 - p, khung, p, 0)
            if i == 0:
                khung = (khung * ease((t + .03) / 1.3)).astype(np.uint8)
            if i == len(SHOTS) - 1:
                khung = (khung * ease((dai - t) / .5)).astype(np.uint8)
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
