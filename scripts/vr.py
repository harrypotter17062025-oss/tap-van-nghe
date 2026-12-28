#!/usr/bin/env python3
"""CLI của project. Chạy: .\\vr.cmd <lệnh>  (hoặc: py scripts\\vr.py <lệnh>)."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

from videorec import media, preview, report  # noqa: E402
from videorec.settings import IMAGE_FORMATS, Paths, load_settings  # noqa: E402
from videorec.timeline import build_timeline, timecode  # noqa: E402


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="vr", description="Phân tích video và tạo preview.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1],
                        help="thư mục project (mặc định: repository này)")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="kiểm tra môi trường")
    importer = commands.add_parser("import", help="sao chép video vào input/video")
    importer.add_argument("path", type=Path)

    video = argparse.ArgumentParser(add_help=False)
    video.add_argument("--video", type=Path, help="chọn video (mặc định: file trong input/video)")
    tuning = argparse.ArgumentParser(add_help=False)
    tuning.add_argument("--interval", type=int, dest="interval_seconds", help="giây mỗi đoạn")
    tuning.add_argument("--frames", type=int, dest="frames_per_segment", help="số ảnh mỗi đoạn")
    tuning.add_argument("--width", type=int, help="chiều rộng ảnh (không phóng to)")
    tuning.add_argument("--format", choices=IMAGE_FORMATS, dest="image_format")

    commands.add_parser("inspect", parents=[video], help="xem metadata video (không ghi gì)")
    commands.add_parser("analyze", parents=[video], help="metadata + chuyển cảnh -> analysis/")
    make = commands.add_parser("preview", parents=[video, tuning], help="tạo preview")
    make.add_argument("--mode", choices=("source", "design"), default="source")
    make.add_argument("--source-run", help="(design) run SOURCE dùng làm mốc")
    commands.add_parser("open", help="mở preview/index.html")
    whole = commands.add_parser("all", parents=[video, tuning],
                                help="kiểm tra -> phân tích -> SOURCE PREVIEW -> mở")
    whole.add_argument("--no-open", action="store_true")
    return parser.parse_args(argv)


def settings_from(args: argparse.Namespace):
    keys = ("interval_seconds", "frames_per_segment", "width", "image_format")
    return load_settings(args.root, **{k: getattr(args, k, None) for k in keys})


def check(paths: Paths) -> None:
    paths.ensure()
    print(f"Python   : {sys.version.split()[0]}")
    for name in ("ffmpeg", "ffprobe"):
        tool = media.find_tool(name)
        first = media.run_tool([tool, "-version"])[0].decode("utf-8", "replace").splitlines()[0]
        print(f"{name:<9}: {first.split(' Copyright')[0]}  [{tool}]")
    print(f"Ổ đĩa trống: {shutil.disk_usage(paths.root).free / 1024**3:.1f} GB")
    videos = media.list_videos(paths.video_dir)
    print(f"Video trong input/video: {len(videos)}" + "".join(f"\n  - {v.name}" for v in videos))
    if shutil.which("git"):
        ignored = subprocess.run(
            ["git", "-C", str(paths.root), "check-ignore", "-q", "input/video/probe.mp4"],
            capture_output=True).returncode
        if ignored == 0:
            print("Git      : input/video được bỏ qua (OK)")
        elif ignored == 1:
            print("Git      : CẢNH BÁO - input/video KHÔNG bị .gitignore")
    print("Đồ họa mới (DESIGN): chưa có công cụ sinh ảnh; chỉ nhận ảnh đặt vào generated/design/")


def inspect(paths: Paths, args) -> None:
    video = media.find_input_video(paths.video_dir, args.video)
    meta = media.probe(video)
    meta["sha256"] = media.sha256_file(video)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    settings = load_settings(paths.root)
    timeline = build_timeline(meta["duration"], settings.interval_seconds,
                              settings.min_tail_seconds)
    last = timeline[-1]
    print(f"Timeline: {len(timeline)} đoạn {settings.interval_seconds}s; đoạn cuối "
          f"{timecode(last.start, ':')} → {last.end:.3f}s")


def open_index(paths: Paths) -> None:
    index = paths.preview / "index.html"
    if not index.is_file():
        raise media.UserError("Chưa có preview. Chạy: .\\vr.cmd all")
    if hasattr(os, "startfile"):
        os.startfile(index)
    else:
        print(index)


def source_preview(paths: Paths, args) -> None:
    video = media.find_input_video(paths.video_dir, args.video)
    run = preview.create_source_preview(paths, video, settings_from(args))
    low = sum(s["low_variation"] for s in run["segments"])
    print(f"SOURCE PREVIEW: {run['frame_count']} ảnh, {len(run['segments'])} đoạn "
          f"({low} đoạn ít thay đổi)\n  Ảnh      : {paths.preview / run['run_id']}\n"
          f"  Xem      : {paths.preview / 'index.html'}\n"
          f"  Đánh giá : {paths.analysis / 'storyboard' / (run['run_id'] + '_review.csv')}")


def main(argv=None) -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parse_args(argv)
    paths = Paths(args.root.resolve())
    try:
        if args.command == "check":
            check(paths)
        elif args.command == "import":
            target, digest, copied = media.import_video(args.path, paths.video_dir)
            print(f"{'Đã sao chép' if copied else 'Đã có sẵn (cùng nội dung)'}: {target}\n"
                  f"SHA-256: {digest}")
        elif args.command == "inspect":
            inspect(paths, args)
        elif args.command == "analyze":
            video = media.find_input_video(paths.video_dir, args.video)
            result = preview.analyze(paths, video, load_settings(paths.root))
            print(f"Đã phân tích: {len(result['scene_changes'])} điểm chuyển cảnh -> "
                  f"analysis/metadata và analysis/scenes ({result['run_id']})")
        elif args.command == "preview" and args.mode == "design":
            run = preview.create_design_preview(paths, args.source_run)
            if run:
                report.write_main_index(paths.preview)
                print(f"DESIGN PREVIEW: {run['frame_count']} ảnh -> {paths.preview / run['run_id']}")
        elif args.command == "preview":
            source_preview(paths, args)
        elif args.command == "open":
            open_index(paths)
        elif args.command == "all":
            check(paths)
            inspect(paths, args)
            source_preview(paths, args)
            if not args.no_open:
                open_index(paths)
    except media.UserError as error:
        print(f"LỖI: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("Đã dừng.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
