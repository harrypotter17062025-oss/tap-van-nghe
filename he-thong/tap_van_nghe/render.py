"""Dựng video: đọc từng đoạn, áp phong cách, ghi hình rồi ghép tiếng."""

from __future__ import annotations

import os
import tempfile
import time
from collections.abc import Iterator
from pathlib import Path

import cv2
import numpy as np

from .config import WORK_DIR, AppError, Config
from .media import Clip, Sources, VideoWriter, add_audio, read_image, read_video
from .styles import Style

_ZOOM = 1.2


def _image_frames(clip: Clip, index: int, count: int, style: Style, config: Config) -> Iterator[np.ndarray]:
    """Ảnh chỉ cần qua AI một lần, sau đó phóng to/thu nhỏ chậm để tạo chuyển động."""
    w, h = config.work_width, config.work_height
    art = style(read_image(clip.path, round(w * _ZOOM), round(h * _ZOOM)))
    art_h, art_w = art.shape[:2]
    for i in range(count):
        t = i / max(count - 1, 1)
        if index % 2:
            t = 1 - t
        scale = w / art_w * (1 + (_ZOOM - 1) * t)
        matrix = np.float32([[scale, 0, (w - art_w * scale) / 2], [0, scale, (h - art_h * scale) / 2]])
        yield cv2.warpAffine(art, matrix, (w, h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def _faded(frame: np.ndarray, position: int, count: int, fade: int) -> np.ndarray:
    level = min(1.0, (position + 1) / fade, max(count - position, 1) / fade) if fade else 1.0
    return frame if level >= 1 else (frame * level).astype(np.uint8)


def render(sources: Sources, style: Style, config: Config, target: Path) -> None:
    """Dựng trong thư mục tạm riêng; chỉ thay video cũ khi bản mới đã hoàn chỉnh."""
    WORK_DIR.mkdir(exist_ok=True)
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=WORK_DIR) as folder:
        _render(sources, style, config, target, Path(folder))


def _render(sources: Sources, style: Style, config: Config, target: Path, work: Path) -> None:
    clips = sources.clips
    expected = [max(1, round(c.duration * config.fps)) for c in clips]
    total = sum(expected)
    fade = round(config.fade_seconds * config.fps) if len(clips) > 1 else 0
    silent, finished = work / "silent.mp4", work / "finished.mp4"

    writer = VideoWriter(silent, config, total / config.fps)
    durations: list[float] = []
    done, start = 0, time.monotonic()
    try:
        for index, (clip, count) in enumerate(zip(clips, expected)):
            if clip.is_image:
                frames = _image_frames(clip, index, count, style, config)
            else:
                frames = map(style, read_video(clip, config))
            written = 0
            for frame in frames:
                writer.write(_faded(frame, written, count, fade))
                written += 1
                done += 1
                if done % config.fps == 0:
                    left = (time.monotonic() - start) / done * max(total - done, 0)
                    percent = min(100, done * 100 // total)
                    print(f"\r{percent:3d}%  {clip.path.name[:40]:40}  còn khoảng {left / 60:.1f} phút ", end="", flush=True)
            if not written:
                raise AppError(f"{clip.path.name} không có khung hình nào.")
            durations.append(written / config.fps)
    finally:
        print()
        writer.close()

    add_audio(silent, finished, clips, durations, sources.music)
    size_mb = finished.stat().st_size / 1e6
    if size_mb > config.max_size_mb:
        raise AppError(f"Video nặng {size_mb:.0f}MB, vượt giới hạn {config.max_size_mb:.0f}MB. Hãy cắt ngắn video.")
    try:
        os.replace(finished, target)  # thay một lần: bản cũ còn nguyên nếu bị ngắt
    except PermissionError:  # Windows không cho thay file đang mở trong trình phát
        target = target.with_name(f"{target.stem}-moi{target.suffix}")
        os.replace(finished, target)
        print("Bản cũ đang mở nên không ghi đè được, đã lưu sang tên khác.")
    print(f"Xong: {target}  ({sum(durations):.1f} giây, {size_mb:.1f}MB, làm trong {(time.monotonic() - start) / 60:.1f} phút)")
