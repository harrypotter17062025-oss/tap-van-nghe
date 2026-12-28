"""Chụp ảnh xem thử: mỗi 10 giây video là một thư mục gồm 3 ảnh, cho từng mẫu."""

from __future__ import annotations

import re
from dataclasses import replace
from pathlib import Path

import cv2
import numpy as np

from .config import CAPTURE_DIR, AppError, Config
from .media import Clip, read_image, read_video
from .styles import Style

SEGMENT_SECONDS = 10
SHOTS = 3


def new_run(folder: Path = CAPTURE_DIR) -> Path:
    """Mỗi lần chụp một thư mục RUN_xxx mới, không xóa và không ghi đè lần trước."""
    folder.mkdir(parents=True, exist_ok=True)
    numbers = [int(m[1]) for p in folder.iterdir() if (m := re.fullmatch(r"RUN_(\d+)", p.name))]
    run = folder / f"RUN_{max(numbers, default=0) + 1:03d}"
    run.mkdir()
    return run


def _segments(clip: Clip) -> list[tuple[str, list[float]]]:
    """Danh sách (tên thư mục, các mốc giây cần chụp)."""
    result = []
    for begin in range(0, max(1, int(np.ceil(clip.duration / SEGMENT_SECONDS))) * SEGMENT_SECONDS, SEGMENT_SECONDS):
        length = min(SEGMENT_SECONDS, clip.duration - begin)
        if begin and length < 1:
            break
        first = int(clip.start + begin)
        times = [clip.start + begin + length * (i + 0.5) / SHOTS for i in range(SHOTS)]
        result.append((f"giay-{first:04d}-{int(np.ceil(clip.start + begin + length)):04d}", times))
    return result


def _save(path: Path, image: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(cv2.imencode(".jpg", image, [cv2.IMWRITE_JPEG_QUALITY, 90])[1].tobytes())


def capture(clips: list[Clip], styles: dict[str, Style], config: Config, folder: Path = CAPTURE_DIR) -> int:
    saved = 0
    for order, clip in enumerate(clips, 1):
        name = f"{order:02d}-{clip.path.stem.strip(' .')}"
        shots: list[tuple[Path, np.ndarray]] = []
        if clip.is_image:
            shots.append((Path(name, "anh-1.jpg"), read_image(clip.path, config.work_width, config.work_height)))
        else:
            for segment, times in _segments(clip):
                for number, second in enumerate(times, 1):
                    frames = read_video(replace(clip, start=second, duration=1.5 / config.fps), config)
                    frame = next(frames, None)
                    frames.close()
                    if frame is not None:
                        shots.append((Path(name, segment, f"anh-{number}.jpg"), frame))
        if not shots:
            raise AppError(f"Không chụp được hình nào từ {clip.path.name}.")
        for template, style in styles.items():
            for relative, frame in shots:
                _save(folder / template / relative, style(frame))
                saved += 1
        print(f"Đã chụp {clip.path.name}")
    return saved
