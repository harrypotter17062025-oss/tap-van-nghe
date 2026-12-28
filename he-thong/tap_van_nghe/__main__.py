"""Lệnh: python -m tap_van_nghe xem-thu | lam-video"""

from __future__ import annotations

import argparse
import re
import sys

from .capture import capture, new_run
from .config import (DEFAULT_TEMPLATE, DRAFT_DIR, INPUT_DIR, SCRIPT_FILE, AppError, load_template,
                     template_names)
from .media import check_tools, find_sources, fit_images_to_music
from .render import render
from .script import apply_script, parse_script
from .styles import load_style


def run() -> None:
    parser = argparse.ArgumentParser(description="Biến video/ảnh trong 01_INPUT thành video hoạt hình.")
    parser.add_argument("viec", choices=("xem-thu", "lam-video"))
    parser.add_argument("--mau", help="tên mẫu trong 03_PREVIEW/01_TEMPLATE; bỏ qua mẫu ghi trong kịch bản")
    parser.add_argument("--ten", default="van-nghe", help="tên video nháp trong 03_PREVIEW/02_CAPTURE/BAN_NHAP (trùng tên sẽ ghi đè)")
    args = parser.parse_args()
    if not re.fullmatch(r"[\w\- ]+", args.ten):
        raise AppError("Tên video chỉ gồm chữ, số, khoảng trắng, gạch ngang và gạch dưới.")

    check_tools()
    script = parse_script(SCRIPT_FILE)
    template = args.mau or script.template or DEFAULT_TEMPLATE
    config = load_template(template)
    INPUT_DIR.mkdir(exist_ok=True)
    sources = find_sources(INPUT_DIR, config.image_seconds)
    if not sources.clips:
        raise AppError("Thư mục 01_INPUT chưa có video hay ảnh nào. Chép video vào 01_INPUT/VIDEO, ảnh vào 01_INPUT/IMAGES, nhạc vào 01_INPUT/AUDIO rồi chạy lại.")
    for path in sources.ignored:
        print(f"Bỏ qua: {path.name} (định dạng chưa hỗ trợ, hoặc đã có một file nhạc khác)")
    if not script.lines:
        fit_images_to_music(sources)
    sources.clips = apply_script(script, sources.clips)

    if args.viec == "xem-thu":
        names = [args.mau] if args.mau else template_names()
        styles = {name: load_style(load_template(name).style) for name in names}
        folder = new_run()
        count = capture(sources.clips, styles, config, folder)
        print(f"Xong: {count} ảnh trong {folder}")
        return

    print(f"{len(sources.clips)} đoạn, mẫu {template}, nhạc: {sources.music.name if sources.music else 'tiếng gốc'}")
    render(sources, load_style(config.style), config, DRAFT_DIR / f"{args.ten}.mp4")
    print("Đây là bản nháp. Xem ưng ý thì chép sang 04_OUTPUT.")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        run()
    except AppError as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nĐã dừng.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
