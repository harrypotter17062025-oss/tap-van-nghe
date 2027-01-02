"""Đưa ảnh thật vào phim: người giữ nguyên, khung cảnh quanh họ được quét cọ sơn dầu như nền phim.

Không sửa khuôn mặt hay dáng người. Ảnh nằm trong 01_INPUT/HOAT_HINH (git bỏ qua).
"""

from __future__ import annotations

import cv2
import numpy as np

from .cau_hinh import INPUT_DIR
from .net_ve import H, W, paint

# Với mỗi ảnh: phần ảnh được lấy (trái, trên, phải, dưới theo tỉ lệ ảnh gốc), rồi vùng giữ nét thật (theo khung phim).
BO_CUC = {
    "ket-1-ao-dai": ((0, .13, 1, .975), (230, 60, 1655, 1060)),
    "ket-2-chuyen-di": ((0, .30, 1, 1), (425, -60, 1500, 1030)),
    "ket-3-lop-hoc": ((0, .13, 1, .88), (30, 210, 1890, 1010)),
    "ket-4-tap-the": ((0, .061, 1, .904), (60, 205, 1860, 850)),
}

NEN_PHIM = {"ket-2-chuyen-di"}


def _dat_vao_khung(anh: np.ndarray, phan: tuple) -> np.ndarray:
    h, w = anh.shape[:2]
    anh = anh[int(phan[1] * h):int(phan[3] * h), int(phan[0] * w):int(phan[2] * w)]
    k = H / anh.shape[0]
    rong = round(anh.shape[1] * k)
    if abs(rong - W) < 40:
        return cv2.resize(anh, (W, H), interpolation=cv2.INTER_CUBIC)
    if rong > W:
        anh = cv2.resize(anh, (rong, H), interpolation=cv2.INTER_CUBIC)
        x = (rong - W) // 2
        return anh[:, x:x + W]
    # Ảnh dọc: kéo màu hai mép ra thành nền; nét cọ sẽ biến phần này thành trời và cỏ.
    anh = cv2.resize(anh, (rong, H), interpolation=cv2.INTER_CUBIC)
    trai = (W - rong) // 2
    nen = cv2.copyMakeBorder(anh, 0, 0, trai, W - rong - trai, cv2.BORDER_REPLICATE)
    mo = cv2.GaussianBlur(nen, (0, 0), 14)
    mo[:, trai:trai + rong] = anh
    return mo


def _mat_na(vung: tuple, seed: int) -> np.ndarray:
    """Mép vùng ảnh thật loang như nét cọ thay vì đường cắt thẳng."""
    rng = np.random.default_rng(seed)
    nhieu = cv2.resize(rng.normal(0, 1, (45, 60)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    trong = np.minimum(np.minimum(x - vung[0], vung[2] - x), np.minimum(y - vung[1], vung[3] - y))
    return cv2.GaussianBlur(np.clip((trong + nhieu * 26) / 60, 0, 1), (0, 0), 5)[..., None]


def khung_anh_that(ten: str, seed: int, nen_phim: np.ndarray) -> np.ndarray | None:
    path = next((p for p in sorted((INPUT_DIR / "HOAT_HINH").glob(f"{ten}.*"))), None)
    if path is None:
        print(f"Không có ảnh 01_INPUT/HOAT_HINH/{ten}, cảnh này dùng hình vẽ.")
        return None
    anh = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)
    if anh is None:
        print(f"Không đọc được {path.name}, cảnh này dùng hình vẽ.")
        return None
    phan, vung = BO_CUC[ten]
    that = _dat_vao_khung(anh, phan)
    # Ảnh dọc không đủ rộng: hai bên là chính khung cảnh vẽ của phim.
    tranh = nen_phim.astype(np.float32) if ten in NEN_PHIM else paint(that, seed)
    m = _mat_na(vung, seed)
    ra = that * m + tranh * (1 - m)
    return np.clip(ra * np.float32([.97, 1.0, 1.03]), 0, 255).astype(np.uint8)  # ấm nhẹ cho hợp màu phim


def quet_co(p: float) -> np.ndarray:
    """Mặt nạ nét cọ quét chéo từ trái sang phải, p từ 0 đến 1."""
    rng = np.random.default_rng(5)
    soc = cv2.resize(rng.random((60, 6)).astype(np.float32), (W, H), interpolation=cv2.INTER_LINEAR)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    duong = (x / W * .8 + y / H * .2) * .72 + soc * .28
    return np.clip((p * 1.12 - duong) * 16, 0, 1)[..., None]
