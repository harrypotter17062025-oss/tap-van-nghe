"""Tìm file trong 01_INPUT/ và đọc/ghi media bằng ffmpeg."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

from .config import AppError, Config

VIDEO_EXT = {".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".wmv", ".mts", ".m2ts", ".3gp", ".mpg"}
IMAGE_EXT = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}
AUDIO_EXT = {".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg"}


@dataclass
class Clip:
    path: Path
    is_image: bool
    duration: float
    has_audio: bool = False
    start: float = 0.0


@dataclass
class Sources:
    clips: list[Clip] = field(default_factory=list)
    music: Path | None = None
    ignored: list[Path] = field(default_factory=list)


def _natural_key(path: Path) -> list:
    return [(0, int(p), "") if p.isdigit() else (1, 0, p) for p in re.split(r"(\d+)", path.as_posix().lower()) if p]


def check_tools() -> None:
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise AppError(f"Không tìm thấy {tool}. Cài bằng lệnh: winget install Gyan.FFmpeg.Essentials")


def probe(path: Path) -> tuple[float, bool]:
    """Trả về (thời lượng giây, có âm thanh hay không)."""
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if result.returncode:
        raise AppError(f"Không đọc được {path.name}: {result.stderr.strip()}")
    info = json.loads(result.stdout)
    duration = float(info.get("format", {}).get("duration", 0))
    if duration <= 0:
        raise AppError(f"Không xác định được thời lượng của {path.name}.")
    return duration, any(s.get("codec_type") == "audio" for s in info.get("streams", []))


def find_sources(folder: Path, image_seconds: float) -> Sources:
    sources = Sources()
    files = sorted((p for p in folder.rglob("*") if p.is_file() and not p.name.startswith(".")), key=_natural_key)
    for path in files:
        ext = path.suffix.lower()
        if ext in VIDEO_EXT:
            duration, has_audio = probe(path)
            sources.clips.append(Clip(path, False, duration, has_audio))
        elif ext in IMAGE_EXT:
            sources.clips.append(Clip(path, True, image_seconds))
        elif ext in AUDIO_EXT and sources.music is None:
            sources.music = path
        else:
            sources.ignored.append(path)

    return sources


def fit_images_to_music(sources: Sources) -> None:
    """Chỉ có ảnh và nhạc: chia đều ảnh theo độ dài bài nhạc."""
    if sources.music and sources.clips and all(c.is_image for c in sources.clips):
        seconds = probe(sources.music)[0] / len(sources.clips)
        for clip in sources.clips:
            clip.duration = seconds


def read_video(clip: Clip, config: Config) -> Iterator[np.ndarray]:
    """Đọc khung hình BGR; video khác tỉ lệ được đặt trên nền mờ thay vì bị cắt."""
    w, h = config.work_width, config.work_height
    graph = (
        f"[0:v:0]fps={config.fps},split[a][b];"
        f"[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:2[bg];"
        f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];"
        f"[bg][fg]overlay=(W-w)/2:(H-h)/2,format=bgr24[v]"
    )
    process = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{clip.start:.6f}", "-i", str(clip.path), "-t", f"{clip.duration:.6f}",
         "-filter_complex", graph, "-map", "[v]", "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE,
    )
    size = w * h * 3
    finished = False
    try:
        while len(data := process.stdout.read(size)) == size:
            yield np.frombuffer(data, np.uint8).reshape(h, w, 3)
        finished = True
    finally:
        process.stdout.close()
        if not finished:
            process.kill()
        code = process.wait()
    if code:
        raise AppError(f"ffmpeg gặp lỗi khi đọc {clip.path.name}.")


def read_image(path: Path, width: int, height: int) -> np.ndarray:
    """Đọc ảnh và đặt vừa khung trên nền mờ."""
    image = cv2.imdecode(np.fromfile(path, np.uint8), cv2.IMREAD_COLOR)  # hỗ trợ tên file tiếng Việt
    if image is None:
        raise AppError(f"Không đọc được ảnh {path.name}.")
    h, w = image.shape[:2]

    cover = max(width / w, height / h)
    bg = cv2.resize(image, (max(width, round(w * cover)), max(height, round(h * cover))))
    top, left = (bg.shape[0] - height) // 2, (bg.shape[1] - width) // 2
    canvas = cv2.GaussianBlur(bg[top:top + height, left:left + width], (0, 0), 25)

    fit = min(width / w, height / h)
    fg = cv2.resize(image, (min(width, round(w * fit)), min(height, round(h * fit))), interpolation=cv2.INTER_AREA)
    top, left = (height - fg.shape[0]) // 2, (width - fg.shape[1]) // 2
    canvas[top:top + fg.shape[0], left:left + fg.shape[1]] = fg
    return canvas


class VideoWriter:
    """Ghi khung hình BGR thành H.264, giới hạn bitrate để file không vượt dung lượng."""

    def __init__(self, path: Path, config: Config, duration: float):
        audio_kbps = 192
        budget = int(config.max_size_mb * 8000 * 0.93 / max(duration, 1)) - audio_kbps
        if budget < 300:
            raise AppError("Video quá dài so với max_size_mb. Hãy cắt ngắn hoặc chia thành nhiều video.")
        rate = min(budget, 12000)
        self._process = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
             "-s", f"{config.work_width}x{config.work_height}", "-r", str(config.fps), "-i", "-",
             "-vf", f"scale={config.output_width}:{config.output_height}:flags=lanczos,unsharp=5:5:0.6,format=yuv420p",
             "-c:v", "libx264", "-preset", "medium", "-tune", "animation", "-crf", "19",
             "-maxrate", f"{rate}k", "-bufsize", f"{rate}k", str(path)],
            stdin=subprocess.PIPE,
        )

    def write(self, frame: np.ndarray) -> None:
        try:
            self._process.stdin.write(frame.tobytes())
        except OSError as exc:
            raise AppError("ffmpeg dừng đột ngột khi ghi video.") from exc

    def close(self) -> None:
        try:
            self._process.stdin.close()
        except OSError:
            pass
        if self._process.wait():
            raise AppError("ffmpeg gặp lỗi khi ghi video.")


def add_audio(silent: Path, target: Path, clips: list[Clip], durations: list[float], music: Path | None) -> None:
    """Ghép nhạc trong 01_INPUT/, nếu không có thì dùng tiếng gốc của từng video."""
    fmt = "aformat=sample_rates=48000:channel_layouts=stereo"
    total = sum(durations)
    inputs: list[str] = []
    if music:
        inputs = ["-i", str(music)]
        graph = f"[1:a:0]{fmt},apad,atrim=0:{total:.6f}[a]"
    else:
        parts, index = [], 1
        for i, (clip, seconds) in enumerate(zip(clips, durations)):
            if clip.has_audio:
                inputs += ["-ss", f"{clip.start:.6f}", "-i", str(clip.path)]
                parts.append(f"[{index}:a:0]aresample=async=1:first_pts=0,{fmt},apad,atrim=0:{seconds:.6f}[a{i}]")
                index += 1
            else:
                parts.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{seconds:.6f}[a{i}]")
        labels = "".join(f"[a{i}]" for i in range(len(clips)))
        graph = ";".join(parts) + f";{labels}concat=n={len(clips)}:v=0:a=1[a]"

    result = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-nostdin", "-i", str(silent), *inputs,
         "-filter_complex", graph, "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         # Xóa metadata để không lộ vị trí GPS, tên máy... của file gốc.
         "-map_metadata", "-1", "-map_chapters", "-1", "-movflags", "+faststart", str(target)],
    )
    if result.returncode:
        raise AppError("ffmpeg gặp lỗi khi ghép âm thanh.")
