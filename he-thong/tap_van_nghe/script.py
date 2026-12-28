"""Đọc kich-ban.txt: chọn mẫu, thứ tự và đoạn cắt của từng file."""

from __future__ import annotations

import re
from dataclasses import dataclass, field, replace
from pathlib import Path

from .config import AppError
from .media import Clip


@dataclass
class Script:
    template: str | None = None
    lines: list[tuple[int, str, str]] = field(default_factory=list)  # (số dòng, tên file, thời gian)


def parse_script(path: Path) -> Script:
    script = Script()
    if not path.exists():
        return script
    try:
        text = path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise AppError("kich-ban.txt cần được lưu với bảng mã UTF-8.") from exc
    for number, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if match := re.fullmatch(r"mau\s*:\s*(.+)", line, re.IGNORECASE):
            script.template = match[1].strip()
            continue
        name, _, when = line.partition("|")
        script.lines.append((number, name.strip(), when.strip()))
    return script


def _seconds(text: str) -> float:
    """Đổi '75', '1:15' hoặc '1:02:03' thành giây."""
    if not re.fullmatch(r"\s*\d+(:\d{1,2}){0,2}(\.\d+)?\s*", text):
        raise ValueError(text)
    total = 0.0
    for part in text.split(":"):
        total = total * 60 + float(part)
    return total


def apply_script(script: Script, clips: list[Clip]) -> list[Clip]:
    """Không có dòng nào trong kịch bản thì dùng tất cả file theo thứ tự tên."""
    if not script.lines:
        return clips
    by_name = {clip.path.name.lower(): clip for clip in clips}
    result = []
    for number, name, when in script.lines:
        where = f"Kịch bản dòng {number}"
        clip = by_name.get(name.lower())
        if clip is None:
            raise AppError(f"{where}: không thấy video/ảnh '{name}' trong 01_INPUT.")
        if when:
            try:
                if clip.is_image:
                    clip = replace(clip, duration=_seconds(when))
                else:
                    start, end = (_seconds(t) for t in when.split("-"))
                    clip = replace(clip, start=start, duration=min(end, clip.duration) - start)
            except ValueError as exc:
                raise AppError(f"{where}: thời gian '{when}' chưa đúng. Video viết 0:10 - 0:45, ảnh viết số giây.") from exc
            if clip.duration <= 0:
                raise AppError(f"{where}: thời gian kết thúc phải sau thời gian bắt đầu và nằm trong video.")
        result.append(clip)
    return result
