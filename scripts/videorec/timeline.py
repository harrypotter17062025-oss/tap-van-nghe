"""Chia timeline và chọn khung hình. Hàm thuần, không gọi FFmpeg."""
from __future__ import annotations

import math
import operator
from dataclasses import dataclass

EPSILON = 1e-6
FLAT_CONTRAST = 6.0      # dưới mức này coi là khung đen/trắng trơn (fade)
LOW_VARIATION = 4.0      # sai khác trung bình (0-255) coi như gần giống nhau
MIN_FRAME_GAP = 0.5      # đoạn cuối quá ngắn thì lấy ít ảnh hơn


@dataclass(frozen=True)
class Segment:
    index: int
    start: float
    end: float
    id: str


def timecode(seconds: float, separator: str = "-") -> str:
    total = int(seconds + EPSILON)
    return separator.join(f"{v:02d}" for v in (total // 3600, total % 3600 // 60, total % 60))


def build_timeline(duration: float, interval: int, min_tail: float = 1.0) -> list[Segment]:
    """Chia [0, duration] thành các đoạn `interval` giây.

    Đoạn cuối giữ đúng phần dư; nếu phần dư ngắn hơn `min_tail` thì gộp vào đoạn trước.
    """
    if duration <= 0 or interval < 1:
        raise ValueError("duration phải > 0 và interval >= 1")
    count = max(1, math.ceil((duration - EPSILON) / interval))
    bounds = [(i * interval, min((i + 1) * interval, duration)) for i in range(count)]
    if count > 1 and bounds[-1][1] - bounds[-1][0] < min_tail:
        _, end = bounds.pop()
        bounds[-1] = (bounds[-1][0], end)
    digits = max(3, len(str(math.ceil(duration))))
    return [
        Segment(i, float(start), float(end),
                f"{int(start):0{digits}d}-{math.ceil(end - EPSILON):0{digits}d}")
        for i, (start, end) in enumerate(bounds)
    ]


def frame_quota(length: float, wanted: int) -> int:
    return max(1, min(wanted, int(length / MIN_FRAME_GAP + EPSILON)))


def difference(a: bytes, b: bytes) -> float:
    return sum(map(abs, map(operator.sub, a, b))) / len(a)


def contrast(signature: bytes) -> float:
    """Độ lệch trung bình của từng kênh RGB; 0 = một màu trơn."""
    total = 0.0
    for channel in range(3):
        values = signature[channel::3]
        mean = sum(values) / len(values)
        total += sum(abs(v - mean) for v in values) / len(values)
    return total / 3


def select_frames(candidates: list[tuple[float, bytes]], start: float, end: float,
                  wanted: int) -> list[int]:
    """Chọn tối đa `wanted` khung: trải đều theo thời gian và khác nhau nhất.

    `candidates` là [(timestamp, chữ ký RGB thu nhỏ)]. Trả về chỉ số, theo thời gian.
    """
    quota = min(wanted, len(candidates))
    if quota <= 0:
        return []
    detail = [contrast(signature) for _, signature in candidates]
    usable = [i for i in range(len(candidates)) if detail[i] >= FLAT_CONTRAST]
    if len(usable) < quota:
        usable = list(range(len(candidates)))
    chosen: list[int] = []

    def score(i: int, center: float):
        novelty = min(
            (difference(candidates[i][1], candidates[j][1]) for j in chosen), default=detail[i]
        )
        return novelty, -abs(candidates[i][0] - center)

    length = end - start
    min_gap = length / (2 * quota)
    for k in range(quota):
        low, high = start + k * length / quota, start + (k + 1) * length / quota
        pool = [i for i in usable if i not in chosen and low <= candidates[i][0] < high]
        spaced = [
            i for i in pool
            if all(abs(candidates[i][0] - candidates[j][0]) >= min_gap for j in chosen)
        ]
        pool = spaced or pool
        if pool:
            chosen.append(max(pool, key=lambda i: score(i, (low + high) / 2)))
    remaining = [i for i in usable if i not in chosen]
    while len(chosen) < quota and remaining:  # cửa sổ bị trống thì bù từ nơi khác
        best = max(remaining, key=lambda i: score(i, (start + end) / 2))
        chosen.append(best)
        remaining.remove(best)
    return sorted(chosen, key=lambda i: candidates[i][0])
