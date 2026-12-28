"""Đường dẫn project và cấu hình (mặc định < config.json < tham số dòng lệnh)."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, fields
from pathlib import Path

from .media import UserError

IMAGE_FORMATS = ("jpg", "png", "webp")


@dataclass(frozen=True)
class Paths:
    root: Path

    @property
    def video_dir(self) -> Path:
        return self.root / "input" / "video"

    @property
    def analysis(self) -> Path:
        return self.root / "analysis"

    @property
    def preview(self) -> Path:
        return self.root / "preview"

    @property
    def design_dir(self) -> Path:
        return self.root / "generated" / "design"

    def ensure(self) -> None:
        for folder in (
            self.video_dir,
            self.analysis / "metadata",
            self.analysis / "scenes",
            self.analysis / "storyboard",
            self.preview,
            self.design_dir,
        ):
            folder.mkdir(parents=True, exist_ok=True)


@dataclass(frozen=True)
class Settings:
    interval_seconds: int = 10
    frames_per_segment: int = 4
    width: int = 640
    image_format: str = "jpg"
    sample_fps: float = 4
    min_tail_seconds: float = 1.0
    scene_threshold: float = 10

    def validate(self) -> "Settings":
        checks = [
            (isinstance(self.interval_seconds, int) and self.interval_seconds >= 1,
             "interval_seconds phải là số nguyên >= 1"),
            (isinstance(self.frames_per_segment, int) and 1 <= self.frames_per_segment <= 12,
             "frames_per_segment phải từ 1 đến 12"),
            (isinstance(self.width, int) and 64 <= self.width <= 3840,
             "width phải từ 64 đến 3840"),
            (self.image_format in IMAGE_FORMATS,
             f"image_format phải là một trong: {', '.join(IMAGE_FORMATS)}"),
            (1 <= self.sample_fps <= 30, "sample_fps phải từ 1 đến 30"),
            (self.min_tail_seconds >= 0, "min_tail_seconds phải >= 0"),
            (0 <= self.scene_threshold <= 100, "scene_threshold phải từ 0 đến 100"),
        ]
        for ok, message in checks:
            if not ok:
                raise UserError(f"Cấu hình không hợp lệ: {message}")
        return self

    def as_dict(self) -> dict:
        return asdict(self)


def load_settings(root: Path, **overrides) -> Settings:
    """Đọc config.json tại root rồi ghi đè bằng các tham số khác None."""
    values: dict = {}
    config = root / "config.json"
    if config.is_file():
        try:
            values = json.loads(config.read_text(encoding="utf-8-sig"))
        except (ValueError, OSError) as error:
            raise UserError(f"Không đọc được {config}: {error}") from error
        unknown = set(values) - {f.name for f in fields(Settings)}
        if unknown:
            raise UserError(f"config.json có khóa không hợp lệ: {', '.join(sorted(unknown))}")
    values.update({key: value for key, value in overrides.items() if value is not None})
    try:
        return Settings(**values).validate()
    except TypeError as error:
        raise UserError(f"Cấu hình sai kiểu dữ liệu: {error}") from error
