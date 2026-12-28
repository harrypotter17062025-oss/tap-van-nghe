"""Phân tích video, tạo SOURCE PREVIEW và DESIGN PREVIEW.

Mỗi lần chạy tạo thư mục run mới; không bao giờ ghi đè kết quả cũ.
"""
from __future__ import annotations

import csv
import itertools
import json
import os
import re
import shutil
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from typing import Callable

from . import report
from .media import UserError, find_tool, probe, run_tool, sha256_file
from .settings import Paths, Settings
from .timeline import (LOW_VARIATION, build_timeline, difference, frame_quota,
                       select_frames, timecode)

SIGNATURE_WIDTH, SIGNATURE_HEIGHT = 32, 18
DESIGN_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".svg"}


def scan_video(video: Path, stream_index: int, settings: Settings):
    """Giải mã video một lần: lấy khung ứng viên (kèm timestamp) và điểm chuyển cảnh."""
    step = 1 / settings.sample_fps
    filters = (
        "scale=320:-2,"
        f"scdet=threshold={settings.scene_threshold},"
        f"select='isnan(prev_selected_t)+gte(t-prev_selected_t,{step - 0.001:.4f})',"
        f"scale={SIGNATURE_WIDTH}:{SIGNATURE_HEIGHT},format=rgb24,showinfo"
    )
    raw, log = run_tool([
        find_tool("ffmpeg"), "-hide_banner", "-nostdin", "-nostats", "-i", str(video),
        "-map", f"0:{stream_index}", "-an", "-sn", "-dn", "-vf", filters,
        "-fps_mode", "passthrough", "-f", "rawvideo", "-",
    ])
    times = [float(t) for t in re.findall(r"showinfo[^\]]*\].*?\bpts_time:\s*(-?[\d.]+)", log)]
    size = SIGNATURE_WIDTH * SIGNATURE_HEIGHT * 3
    count = len(raw) // size
    if not count or count != len(times):
        raise UserError(f"Không giải mã được video (khung: {count}, timestamp: {len(times)})")
    candidates = [(max(0.0, t), raw[i * size:(i + 1) * size]) for i, t in enumerate(times)]
    scenes = [
        {"time": round(float(time), 3), "score": float(score)}
        for score, time in re.findall(
            r"lavfi\.scd\.score:\s*([\d.]+),\s*lavfi\.scd\.time:\s*([\d.]+)", log)
    ]
    return candidates, scenes


def extract_frame(video: Path, meta: dict, time: float, output: Path, settings: Settings) -> None:
    seek = max(0.0, time - 0.5 / (meta["fps"] or 30))  # lùi nửa khung để không trượt frame
    args = [
        find_tool("ffmpeg"), "-hide_banner", "-loglevel", "error", "-nostdin", "-n",
        "-ss", f"{seek:.4f}", "-i", str(video),
        "-map", f"0:{meta['video_stream_index']}", "-frames:v", "1",
        "-vf", f"scale='trunc(min({settings.width},iw)/2)*2':-2",
    ]
    if settings.image_format == "jpg":
        args += ["-q:v", "3"]
    elif settings.image_format == "webp":
        args += ["-quality", "85"]
    run_tool(args + ["-update", "1", str(output)])
    if not output.is_file() or output.stat().st_size == 0:
        raise UserError(f"Không trích được khung hình tại {time:.3f}s")


def new_run(preview_dir: Path, prefix: str) -> tuple[str, Path, Path]:
    """Cấp run-id mới. Trả về (id, thư mục tạm .partial, thư mục cuối)."""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    for attempt in itertools.count(1):
        run_id = f"{prefix}-{stamp}" + (f"-{attempt}" if attempt > 1 else "")
        final, work = preview_dir / run_id, preview_dir / f"{run_id}.partial"
        if final.exists():
            continue
        try:
            work.mkdir(parents=True)
        except FileExistsError:
            continue
        return run_id, work, final


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8") as handle:  # "x": không ghi đè
        json.dump(data, handle, ensure_ascii=False, indent=2)


def write_analysis(paths: Paths, run_id: str, metadata: dict, scenes: list[dict],
                   settings: Settings) -> None:
    write_json(paths.analysis / "metadata" / f"{run_id}.json", metadata)
    write_json(paths.analysis / "scenes" / f"{run_id}.json",
               {"threshold": settings.scene_threshold, "scene_changes": scenes})


def analyze(paths: Paths, video: Path, settings: Settings) -> dict:
    """Chỉ phân tích: metadata + chuyển cảnh, không tạo ảnh."""
    paths.ensure()
    meta = probe(video)
    meta["sha256"] = sha256_file(video)
    _, scenes = scan_video(video, meta["video_stream_index"], settings)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    run_id = f"analyze-{stamp}"
    write_analysis(paths, run_id, meta, scenes, settings)
    return {"run_id": run_id, "metadata": meta, "scene_changes": scenes}


def create_source_preview(paths: Paths, video: Path, settings: Settings,
                          log: Callable[[str], None] = print) -> dict:
    paths.ensure()
    meta = probe(video)
    meta["sha256"] = sha256_file(video)
    log("Đang quét video (một lượt giải mã)...")
    candidates, scenes = scan_video(video, meta["video_stream_index"], settings)
    # Một số định dạng chỉ có độ dài container (có thể dài hơn hình): chặn theo khung thật.
    last_possible = candidates[-1][0] + 1 / settings.sample_fps + 1 / (meta["fps"] or 30)
    duration = min(meta["duration"], last_possible)
    timeline = build_timeline(duration, settings.interval_seconds, settings.min_tail_seconds)

    run_id, work, final = new_run(paths.preview, "source")
    try:
        segments, jobs = [], []
        for segment in timeline:
            upper = segment.end if segment is not timeline[-1] else float("inf")
            pool = [c for c in candidates if segment.start <= c[0] < upper and c[0] < duration]
            quota = frame_quota(segment.end - segment.start, settings.frames_per_segment)
            chosen = select_frames(pool, segment.start, segment.end, quota)
            (work / segment.id).mkdir()
            prefix = segment.id.split("-")[0]
            frames = []
            for order, i in enumerate(chosen, 1):
                time = pool[i][0]
                name = f"{prefix}_{timecode(time)}_{order:02d}.{settings.image_format}"
                others = [difference(pool[i][1], pool[j][1]) for j in chosen if j != i]
                frames.append({
                    "file": name,
                    "path": f"{run_id}/{segment.id}/{name}",
                    "timestamp": round(time, 3),
                    "timecode": timecode(time, ":"),
                    "nearest_difference": round(min(others), 2) if others else None,
                })
                jobs.append((time, work / segment.id / name))
            gaps = [f["nearest_difference"] for f in frames if f["nearest_difference"] is not None]
            segments.append({
                "id": segment.id,
                "start": segment.start,
                "end": round(segment.end, 3),
                "low_variation": bool(gaps) and max(gaps) < LOW_VARIATION,
                "scene_changes": [
                    s["time"] for s in scenes if segment.start <= s["time"] < upper
                ],
                "frames": frames,
            })

        log(f"Đang trích {len(jobs)} ảnh cho {len(segments)} đoạn...")
        with ThreadPoolExecutor(max_workers=min(6, os.cpu_count() or 2)) as pool_executor:
            list(pool_executor.map(
                lambda job: extract_frame(video, meta, job[0], job[1], settings), jobs))

        if sha256_file(video) != meta["sha256"]:
            raise UserError("CẢNH BÁO: video gốc đã thay đổi trong lúc chạy. Hủy kết quả.")

        run = {
            "run_id": run_id,
            "type": "SOURCE",
            "created": datetime.now().isoformat(),
            "video": meta,
            "settings": settings.as_dict(),
            "frame_count": len(jobs),
            "segments": segments,
        }
        for segment in segments:
            write_json(work / segment["id"] / "manifest.json", {
                "type": "SOURCE", "run_id": run_id, "source_file": meta["file"],
                "source_sha256": meta["sha256"], **segment,
            })
        write_json(work / "run.json", run)
        report.write_run_page(work, run)
        work.rename(final)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)  # chỉ xóa phần dở dang của chính lần chạy này
        raise

    write_analysis(paths, run_id, meta, scenes, settings)
    write_review_sheet(paths.analysis / "storyboard" / f"{run_id}_review.csv", segments)
    report.write_main_index(paths.preview)
    return run


def write_review_sheet(path: Path, segments: list[dict]) -> None:
    """Phiếu đánh giá để con người điền; mở được bằng Excel."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "x", encoding="utf-8-sig", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["segment", "start", "end", "scene_changes", "low_variation",
                         "decision (keep/redesign/drop)", "notes"])
        for segment in segments:
            writer.writerow([
                segment["id"], timecode(segment["start"], ":"), timecode(segment["end"], ":"),
                " ".join(timecode(t, ":") for t in segment["scene_changes"]),
                "yes" if segment["low_variation"] else "", "", "",
            ])


def load_runs(preview_dir: Path) -> list[dict]:
    """Các run đã hoàn tất, cũ trước mới sau."""
    runs = []
    for path in preview_dir.glob("*/run.json"):
        if path.parent.name.endswith(".partial"):
            continue
        try:
            runs.append(json.loads(path.read_text(encoding="utf-8")))
        except (ValueError, OSError):
            print(f"Bỏ qua manifest hỏng: {path}")
    return sorted(runs, key=lambda r: r["created"])


def create_design_preview(paths: Paths, source_run_id: str | None = None,
                          log: Callable[[str], None] = print) -> dict | None:
    """Ghép ảnh thiết kế MỚI (người hoặc công cụ đặt vào generated/design) cạnh ảnh gốc.

    Project chưa có công cụ tự sinh đồ họa: hàm này không tạo ra ảnh nào.
    """
    paths.ensure()
    sources = [r for r in load_runs(paths.preview) if r["type"] == "SOURCE"]
    if source_run_id:
        sources = [r for r in sources if r["run_id"] == source_run_id]
    if not sources:
        raise UserError("Chưa có SOURCE PREVIEW phù hợp. Chạy: .\\vr.cmd preview")
    source = sources[-1]

    found = {}
    for segment in source["segments"]:
        folder = paths.design_dir / segment["id"]
        if folder.is_dir():
            files = sorted(p for p in folder.iterdir()
                           if p.is_file() and p.suffix.lower() in DESIGN_EXTENSIONS)
            if files:
                found[segment["id"]] = files
    known = {s["id"] for s in source["segments"]}
    for folder in paths.design_dir.iterdir():
        if folder.is_dir() and folder.name not in known:
            log(f"Cảnh báo: bỏ qua generated/design/{folder.name} (không khớp đoạn nào)")
    if not found:
        log("DESIGN PREVIEW: 0 ảnh. Project chưa có công cụ sinh đồ họa mới (AI/renderer).\n"
            f"  Đặt ảnh thiết kế vào generated/design/<đoạn>/ (ví dụ {source['segments'][0]['id']})"
            " rồi chạy lại.")
        return None

    source_hashes = {
        sha256_file(paths.preview / frame["path"])
        for segment in source["segments"] for frame in segment["frames"]
        if (paths.preview / frame["path"]).is_file()
    }
    for files in found.values():
        for file in files:
            if sha256_file(file) in source_hashes:
                raise UserError(f"{file} là bản sao ảnh SOURCE, không phải thiết kế mới.")

    run_id, work, final = new_run(paths.preview, "design")
    try:
        segments = []
        for segment in source["segments"]:
            (work / segment["id"]).mkdir()
            designs = []
            for file in found.get(segment["id"], []):
                shutil.copy2(file, work / segment["id"] / file.name)
                designs.append({"file": file.name,
                                "path": f"{run_id}/{segment['id']}/{file.name}"})
            entry = {**segment, "designs": designs}
            write_json(work / segment["id"] / "manifest.json", {
                "type": "DESIGN", "run_id": run_id, "source_run": source["run_id"],
                "id": segment["id"], "start": segment["start"], "end": segment["end"],
                "designs": designs,
            })
            segments.append(entry)
        run = {
            "run_id": run_id,
            "type": "DESIGN",
            "created": datetime.now().isoformat(),
            "source_run": source["run_id"],
            "video": source["video"],
            "settings": source["settings"],
            "frame_count": sum(len(files) for files in found.values()),
            "segments": segments,
        }
        write_json(work / "run.json", run)
        report.write_run_page(work, run)
        work.rename(final)
    except BaseException:
        shutil.rmtree(work, ignore_errors=True)
        raise
    report.write_main_index(paths.preview)
    return run
