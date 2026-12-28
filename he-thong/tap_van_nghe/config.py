"""Đường dẫn và các mẫu (template) phong cách."""

from __future__ import annotations

import tomllib
from dataclasses import dataclass
from pathlib import Path

SYSTEM_DIR = Path(__file__).resolve().parent.parent
ROOT = SYSTEM_DIR.parent
INPUT_DIR = ROOT / "01_INPUT"  # gồm VIDEO, IMAGES, AUDIO
TEMPLATE_DIR = ROOT / "03_PREVIEW" / "01_TEMPLATE"
CAPTURE_DIR = ROOT / "03_PREVIEW" / "02_CAPTURE"
DRAFT_DIR = CAPTURE_DIR / "BAN_NHAP"  # video dựng thử; duyệt rồi mới chép sang 04_OUTPUT
SCRIPT_FILE = ROOT / "02_KICH_BAN" / "kich-ban.txt"
WORK_DIR = SYSTEM_DIR / ".tam"
MODEL_DIR = SYSTEM_DIR / "models"

DEFAULT_TEMPLATE = "anime-am"


class AppError(Exception):
    """Lỗi có thông báo dành cho người dùng."""


@dataclass
class Config:
    style: str
    fps: int = 12
    image_seconds: float = 5.0
    fade_seconds: float = 0.4
    work_width: int = 960  # vừa sức card 2GB
    work_height: int = 540
    output_width: int = 1920
    output_height: int = 1080
    max_size_mb: float = 90  # GitHub từ chối file trên 100MB


def template_names() -> list[str]:
    return sorted(p.stem for p in TEMPLATE_DIR.glob("*.toml"))


def load_template(name: str) -> Config:
    if name not in template_names():
        raise AppError(f"Không có mẫu '{name}'. Các mẫu hiện có: {', '.join(template_names())}.")
    path = TEMPLATE_DIR / f"{name}.toml"
    try:
        config = Config(**tomllib.loads(path.read_text(encoding="utf-8-sig")))
        valid = min(config.fps, config.image_seconds, config.max_size_mb) > 0 and config.fade_seconds >= 0
    except (OSError, ValueError, TypeError) as exc:
        raise AppError(f"Mẫu {path.name} viết chưa đúng: {exc}") from exc
    if not valid:
        raise AppError(f"Mẫu {path.name} có số không hợp lệ (phải lớn hơn 0).")
    return config
