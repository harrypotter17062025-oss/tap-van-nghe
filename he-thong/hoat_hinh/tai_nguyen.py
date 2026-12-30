"""Tải một lần phông chữ và giọng đọc vào he-thong/models, có kiểm mã băm."""

from __future__ import annotations

import base64
import functools
import hashlib
import io
import tarfile
import urllib.request
from pathlib import Path

from .cau_hinh import MODEL_DIR, AppError

_FONT = ("https://raw.githubusercontent.com/google/fonts/main/ofl/montserrat/Montserrat%5Bwght%5D.ttf",
         "0f7b311b2f3279e4eef9b2f968bcdbab6e28f4daeb1f049f4f278a902bcd82f7")
_GIONG = ("https://github.com/k2-fsa/sherpa-onnx/releases/download/tts-models/vits-piper-vi_VN-vais1000-medium.tar.bz2",
          "fa1367710767d36ed5cf13b4a449e20c35ffd12791c2e47c2e64142bfa55551a")


def _tai(url: str, sha256: str, ten: str) -> bytes:
    print(f"Đang tải {ten}...")
    try:
        with urllib.request.urlopen(url, timeout=120) as response:
            data = response.read()
    except OSError as exc:
        raise AppError(f"Không tải được {ten}: {exc}. Kiểm tra mạng rồi chạy lại.") from exc
    if hashlib.sha256(data).hexdigest() != sha256:
        raise AppError(f"{ten} tải về không đúng mã kiểm tra, đã dừng để an toàn.")
    MODEL_DIR.mkdir(exist_ok=True)
    return data


@functools.lru_cache(None)
def font_css() -> str:
    """Nhúng thẳng phông Montserrat (giấy phép OFL) để máy nào cũng ra chữ giống nhau."""
    path = MODEL_DIR / "Montserrat.ttf"
    if not path.exists():
        path.write_bytes(_tai(*_FONT, "phông chữ Montserrat (khoảng 1MB)"))
    data = base64.b64encode(path.read_bytes()).decode()
    return "@font-face{font-family:Montserrat;font-weight:100 900;src:url(data:font/ttf;base64," + data + ")}"


def giong_doc() -> Path:
    """Thư mục giọng đọc tiếng Việt vais1000 (giấy phép CC BY 4.0)."""
    folder = MODEL_DIR / "vits-piper-vi_VN-vais1000-medium"
    if not (folder / "tokens.txt").exists():
        data = _tai(*_GIONG, "giọng đọc tiếng Việt (khoảng 67MB)")
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2") as tar:
            tar.extractall(MODEL_DIR, filter="data")
    return folder
