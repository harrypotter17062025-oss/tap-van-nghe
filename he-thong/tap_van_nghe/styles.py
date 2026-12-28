"""Các phong cách hoạt hình. Mỗi phong cách là một hàm nhận và trả về ảnh BGR."""

from __future__ import annotations

import hashlib
import urllib.request
from collections.abc import Callable

import cv2
import numpy as np

from .config import MODEL_DIR, AppError

Style = Callable[[np.ndarray], np.ndarray]

_BASE_URL = "https://github.com/TachibanaYoshino/AnimeGANv3/releases/download/v1.1.0/"
_MODELS = {
    "hayao": ("AnimeGANv3_Hayao_36.onnx", "95ba7b219073fd5b12f569bc38056ffd3019cf4caf15b1feb9f73d1286c9f69d"),
    "shinkai": ("AnimeGANv3_Shinkai_37.onnx", "8dc4d789c44db472447806583c56809e155280225b991bd79f9e2cb20793dcb9"),
}
STYLE_NAMES = (*_MODELS, "nhanh")


def _model_bytes(name: str) -> bytes:
    filename, sha256 = _MODELS[name]
    path = MODEL_DIR / filename
    if path.exists():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() == sha256:
            return data
    print(f"Đang tải model {filename} (khoảng 4MB)...")
    try:
        with urllib.request.urlopen(_BASE_URL + filename, timeout=60) as response:
            data = response.read()
    except OSError as exc:
        raise AppError(f"Không tải được model: {exc}. Kiểm tra mạng hoặc dùng mẫu hoat-hinh-nhanh.") from exc
    if hashlib.sha256(data).hexdigest() != sha256:
        raise AppError("Model tải về không đúng mã kiểm tra, đã dừng để an toàn.")
    MODEL_DIR.mkdir(exist_ok=True)
    path.write_bytes(data)
    return data


def _anime(name: str) -> Style:
    import onnxruntime as ort

    options = ort.SessionOptions()
    options.log_severity_level = 3
    options.enable_mem_pattern = False  # DirectML yêu cầu
    available = ort.get_available_providers()
    providers = [p for p in ("DmlExecutionProvider", "CUDAExecutionProvider") if p in available]
    session = ort.InferenceSession(_model_bytes(name), options, providers=[*providers, "CPUExecutionProvider"])
    if session.get_providers()[0] == "CPUExecutionProvider":
        print("Cảnh báo: không dùng được card đồ họa, AI sẽ chạy rất chậm. Nên dùng mẫu hoat-hinh-nhanh.")
    input_name = session.get_inputs()[0].name

    def apply(frame: np.ndarray) -> np.ndarray:
        h, w = frame.shape[:2]
        size = (-(-w // 8) * 8, -(-h // 8) * 8)  # model cần kích thước chia hết cho 8
        rgb = cv2.cvtColor(cv2.resize(frame, size), cv2.COLOR_BGR2RGB)
        try:
            result = session.run(None, {input_name: rgb[None].astype(np.float32) / 127.5 - 1})[0][0]
        except Exception as exc:  # onnxruntime không có lớp lỗi chung
            raise AppError(f"AI gặp lỗi, có thể do thiếu bộ nhớ card. Đóng bớt ứng dụng hoặc dùng mẫu hoat-hinh-nhanh.\n{exc}") from exc
        image = np.clip((result + 1) * 127.5, 0, 255).astype(np.uint8)
        return cv2.resize(cv2.cvtColor(image, cv2.COLOR_RGB2BGR), (w, h))

    return apply


def _fast_cartoon(frame: np.ndarray) -> np.ndarray:
    """Làm phẳng màu, tăng độ rực và vẽ thêm nét viền."""
    h, w = frame.shape[:2]
    small = cv2.resize(frame, (w // 2, h // 2), interpolation=cv2.INTER_AREA)
    for _ in range(3):
        small = cv2.bilateralFilter(small, 7, 40, 7)
    color = cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)

    hsv = cv2.cvtColor(color, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255)
    levels = 10
    value = hsv[..., 2] / 255 * levels
    step = np.floor(value)
    hsv[..., 2] = (step + np.clip((value - step - 0.35) / 0.3, 0, 1)) / levels * 255  # bậc màu có mép mềm
    color = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    gray = cv2.medianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), 7)
    edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 4)
    ink = cv2.GaussianBlur(edges, (3, 3), 0)[..., None].astype(np.float32) / 255
    return (color * (0.25 + 0.75 * ink)).astype(np.uint8)


def load_style(name: str) -> Style:
    if name == "nhanh":
        return _fast_cartoon
    if name in _MODELS:
        return _anime(name)
    raise AppError(f"Không có phong cách '{name}'. Chọn một trong: {', '.join(STYLE_NAMES)}.")
