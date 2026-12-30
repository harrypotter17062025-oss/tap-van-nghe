"""Đường dẫn, tên riêng và các hằng số chung của phim hoạt hình."""

from __future__ import annotations

import tomllib

from tap_van_nghe.config import DRAFT_DIR, INPUT_DIR, MODEL_DIR, SYSTEM_DIR, WORK_DIR, AppError  # noqa: F401

HERE = SYSTEM_DIR / "hoat_hinh"
TAM_DIR = WORK_DIR / "hoat_hinh"  # git bỏ qua
NEN_DIR, ANH_DIR, CLIP_DIR = TAM_DIR / "nen", TAM_DIR / "anh", TAM_DIR / "clip"
FPS = 30
TEN_FILM = "di-de-tro-ve-5-phut"


def doc_ten() -> dict:
    """Mẫu công khai, rồi chồng file riêng ten_rieng.toml lên (chỉ có trên máy, git bỏ qua)."""
    ten: dict = {}
    for name in ("ten_rieng.mau.toml", "ten_rieng.toml"):
        path = HERE / name
        if path.exists():
            try:
                ten |= tomllib.loads(path.read_text(encoding="utf-8-sig"))
            except ValueError as exc:
                raise AppError(f"{name} viết chưa đúng: {exc}") from exc
    return ten


TEN = doc_ten()


def tao_thu_muc() -> None:
    for folder in (NEN_DIR, ANH_DIR, CLIP_DIR, DRAFT_DIR):
        folder.mkdir(parents=True, exist_ok=True)
