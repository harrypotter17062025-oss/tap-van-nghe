"""Tìm FFmpeg/FFprobe, đọc metadata, băm file và nhập video an toàn.

Nguyên tắc: file video gốc chỉ được mở để ĐỌC.
"""
from __future__ import annotations

import glob
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

VIDEO_EXTENSIONS = {
    ".mp4", ".mov", ".mkv", ".avi", ".webm", ".m4v", ".wmv",
    ".mts", ".m2ts", ".flv", ".mpg", ".mpeg",
}


class UserError(Exception):
    """Lỗi do đầu vào hoặc môi trường: chỉ in thông báo, không in traceback."""


def find_tool(name: str) -> str:
    """Tìm ffmpeg/ffprobe: biến môi trường -> PATH -> thư mục cài của winget."""
    variable = f"{name.upper()}_PATH"
    override = os.environ.get(variable)
    if override:
        if Path(override).is_file():
            return override
        raise UserError(f"{variable} trỏ tới file không tồn tại: {override}")
    found = shutil.which(name)
    if found:
        return found
    local = os.environ.get("LOCALAPPDATA")
    if local:
        # winget sửa PATH nhưng terminal đang mở chưa nhận, nên dò trực tiếp.
        pattern = os.path.join(
            glob.escape(local), "Microsoft", "WinGet", "Packages",
            "Gyan.FFmpeg*", "*", "bin", f"{name}.exe",
        )
        matches = sorted(glob.glob(pattern))
        if matches:
            return matches[-1]
    raise UserError(
        f"Không tìm thấy {name}. Cài bằng: winget install --id Gyan.FFmpeg.Essentials -e\n"
        f"  hoặc đặt biến môi trường {variable} trỏ tới file thực thi."
    )


def run_tool(args: list[str]) -> tuple[bytes, str]:
    """Chạy công cụ ngoài, trả về (stdout, stderr). Lỗi -> UserError."""
    process = subprocess.run(args, capture_output=True, stdin=subprocess.DEVNULL)
    stderr = process.stderr.decode("utf-8", "replace")
    if process.returncode != 0:
        tail = "\n  ".join(stderr.strip().splitlines()[-5:])
        raise UserError(f"{Path(args[0]).stem} thất bại (mã {process.returncode}):\n  {tail}")
    return process.stdout, stderr


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _number(value) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _rate(value: str | None) -> float:
    numerator, _, denominator = (value or "0/0").partition("/")
    bottom = _number(denominator or 1)
    return _number(numerator) / bottom if bottom else 0.0


def probe(video: Path) -> dict:
    """Metadata của video. Ném UserError nếu thiếu, rỗng, hỏng hoặc không phải video."""
    if not video.is_file():
        raise UserError(f"Không tìm thấy file video: {video}")
    if video.stat().st_size == 0:
        raise UserError(f"File video rỗng: {video.name}")
    try:
        stdout, _ = run_tool([
            find_tool("ffprobe"), "-v", "error", "-show_format", "-show_streams",
            "-of", "json", str(video),
        ])
        data = json.loads(stdout.decode("utf-8", "replace"))
    except (UserError, ValueError) as error:
        if "Không tìm thấy" in str(error):
            raise
        raise UserError(f"File video bị lỗi hoặc không đọc được: {video.name}\n  {error}") from error

    streams = data.get("streams", [])
    container = data.get("format", {})
    videos = [
        s for s in streams
        if s.get("codec_type") == "video" and not s.get("disposition", {}).get("attached_pic")
    ]
    format_name = container.get("format_name", "")
    if not videos or "image2" in format_name or format_name.endswith("_pipe"):
        raise UserError(f"File không chứa video: {video.name}")
    stream = videos[0]

    container_duration = _number(container.get("duration"))
    video_duration = _number(stream.get("duration"))
    # Ưu tiên độ dài luồng hình: audio dài hơn thì phần dư không có ảnh để trích.
    duration = video_duration or container_duration
    if duration <= 0:
        raise UserError(f"Không xác định được thời lượng video: {video.name}")

    width, height = stream.get("width", 0), stream.get("height", 0)
    rotation = 0
    for side_data in stream.get("side_data_list", []):
        rotation = int(_number(side_data.get("rotation", rotation)))
    if abs(rotation) % 180 == 90:
        width, height = height, width

    return {
        "file": video.name,
        "size_bytes": video.stat().st_size,
        "container": format_name,
        "duration": round(duration, 6),
        "container_duration": round(container_duration, 6),
        "width": width,
        "height": height,
        "rotation": rotation,
        "fps": round(_rate(stream.get("avg_frame_rate")) or _rate(stream.get("r_frame_rate")), 3),
        "video_codec": stream.get("codec_name"),
        "pixel_format": stream.get("pix_fmt"),
        "video_stream_index": stream.get("index", 0),
        "audio_streams": [
            {
                "codec": s.get("codec_name"),
                "sample_rate": int(_number(s.get("sample_rate"))),
                "channels": s.get("channels"),
                "duration": round(_number(s.get("duration")), 6),
            }
            for s in streams if s.get("codec_type") == "audio"
        ],
    }


def list_videos(video_dir: Path) -> list[Path]:
    if not video_dir.is_dir():
        return []
    return sorted(
        p for p in video_dir.iterdir()
        if p.is_file() and p.suffix.lower() in VIDEO_EXTENSIONS
    )


def find_input_video(video_dir: Path, explicit: Path | None = None) -> Path:
    if explicit:
        if not explicit.is_file():
            raise UserError(f"Không tìm thấy file video: {explicit}")
        return explicit.resolve()
    videos = list_videos(video_dir)
    if not videos:
        raise UserError(
            f"Chưa có video trong {video_dir}\n"
            '  Nhập video bằng: .\\vr.cmd import "D:\\đường dẫn\\video.mp4"'
        )
    if len(videos) > 1:
        names = "\n  - ".join(v.name for v in videos)
        raise UserError(f"Có nhiều video, hãy chọn bằng --video:\n  - {names}")
    return videos[0]


def import_video(source: Path, video_dir: Path) -> tuple[Path, str, bool]:
    """Sao chép (không di chuyển) video vào input/video, giữ tên, không ghi đè.

    Trả về (đường dẫn đích, sha256, True nếu vừa sao chép).
    """
    source = source.resolve()
    if not source.is_file():
        raise UserError(f"Không tìm thấy file video: {source}")
    if source.suffix.lower() not in VIDEO_EXTENSIONS:
        raise UserError(f"Định dạng không được hỗ trợ: {source.suffix or '(không có đuôi)'}")
    probe(source)  # từ chối file hỏng trước khi sao chép
    digest = sha256_file(source)
    video_dir.mkdir(parents=True, exist_ok=True)
    target = video_dir / source.name
    if target.exists():
        if sha256_file(target) == digest:
            return target, digest, False
        raise UserError(
            f"Đã có file KHÁC cùng tên trong input/video: {target.name}\n"
            "  Không ghi đè. Hãy đổi tên bản sao của bạn rồi nhập lại."
        )
    handle, temporary_name = tempfile.mkstemp(dir=video_dir, suffix=".partial")
    temporary = Path(temporary_name)
    try:
        with os.fdopen(handle, "wb") as output, open(source, "rb") as original:
            shutil.copyfileobj(original, output, 1024 * 1024)
        if sha256_file(temporary) != digest:
            raise UserError("Bản sao không khớp hash với file gốc; đã hủy.")
        os.rename(temporary, target)  # trên Windows rename không ghi đè
    finally:
        temporary.unlink(missing_ok=True)
    return target, digest, True
