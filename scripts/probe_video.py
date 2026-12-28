"""Metadata Extraction — doc metadata that cua video bang ffprobe.

Thoi luong LUON lay tu ffprobe, khong bao gio hardcode.

Vi du:
    python scripts/probe_video.py tests/fixtures/fixture_synthetic_307s.mp4
    python scripts/probe_video.py "input/video/tiet-muc.mp4" --json-only
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    PROJECT_ROOT,
    PipelineError,
    fail,
    find_tool,
    is_fixture,
    load_config,
    parse_rational,
    resolve_video,
    run_tool,
    sha256_file,
    utc_now_iso,
    write_json,
)


def ffprobe_json(video: Path, cfg: dict) -> dict:
    exe = find_tool("ffprobe", cfg)
    argv = [
        exe,
        "-v", "error",
        "-print_format", "json",
        "-show_format",
        "-show_streams",
        str(video),
    ]
    proc = run_tool(argv, what=f"ffprobe tren {video.name}")
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise PipelineError(f"ffprobe tra ve JSON khong doc duoc: {exc}") from exc


def _duration_seconds(raw: dict) -> float:
    """Thoi luong chinh xac bang giay, uu tien format.duration roi den stream."""
    fmt = raw.get("format") or {}
    for candidate in (fmt.get("duration"),):
        val = parse_rational(candidate)
        if val and val > 0:
            return float(val)
    for st in raw.get("streams") or []:
        val = parse_rational(st.get("duration"))
        if val and val > 0:
            return float(val)
    raise PipelineError(
        "ffprobe khong bao cao duoc thoi luong video. File co the hong hoac khong phai video."
    )


def build_metadata(video: Path, cfg: dict) -> dict:
    raw = ffprobe_json(video, cfg)
    fmt = raw.get("format") or {}
    streams = raw.get("streams") or []
    vstreams = [s for s in streams if s.get("codec_type") == "video"]
    astreams = [s for s in streams if s.get("codec_type") == "audio"]

    if not vstreams:
        raise PipelineError(f"Khong co stream video nao trong {video} — khong xu ly duoc.")

    v = vstreams[0]
    duration = _duration_seconds(raw)

    fps_avg_raw = v.get("avg_frame_rate")
    fps_r_raw = v.get("r_frame_rate")

    audio_info = []
    for a in astreams:
        audio_info.append({
            "index": a.get("index"),
            "codec": a.get("codec_name"),
            "sample_rate_hz": int(a["sample_rate"]) if a.get("sample_rate") else None,
            "channels": a.get("channels"),
            "channel_layout": a.get("channel_layout"),
            "bit_rate_bps": int(a["bit_rate"]) if a.get("bit_rate") else None,
            "duration_seconds": parse_rational(a.get("duration")),
        })

    meta = {
        "schema": "tap-van-nghe/video-metadata/1",
        "probed_at_utc": utc_now_iso(),
        "source": {
            "path": str(video),
            "path_relative_to_project": _rel(video),
            "file_name": video.name,
            "file_size_bytes": video.stat().st_size,
            "sha256": sha256_file(video),
            "is_fixture": is_fixture(video),
            "role": "fixture" if is_fixture(video) else "source",
        },
        "container": {
            "format_name": fmt.get("format_name"),
            "format_long_name": fmt.get("format_long_name"),
            "bit_rate_bps": int(fmt["bit_rate"]) if fmt.get("bit_rate") else None,
            "nb_streams": fmt.get("nb_streams"),
        },
        "duration_seconds": round(duration, 6),
        "duration_timecode": seconds_to_timecode(duration),
        "video": {
            "codec": v.get("codec_name"),
            "codec_long_name": v.get("codec_long_name"),
            "profile": v.get("profile"),
            "pix_fmt": v.get("pix_fmt"),
            "width": v.get("width"),
            "height": v.get("height"),
            "resolution": f"{v.get('width')}x{v.get('height')}",
            "sample_aspect_ratio": v.get("sample_aspect_ratio"),
            "display_aspect_ratio": v.get("display_aspect_ratio"),
            "avg_frame_rate_rational": fps_avg_raw,
            "avg_frame_rate": parse_rational(fps_avg_raw),
            "r_frame_rate_rational": fps_r_raw,
            "r_frame_rate": parse_rational(fps_r_raw),
            "nb_frames": int(v["nb_frames"]) if str(v.get("nb_frames", "")).isdigit() else None,
            "bit_rate_bps": int(v["bit_rate"]) if v.get("bit_rate") else None,
        },
        "audio": {
            "stream_count": len(astreams),
            "streams": audio_info,
        },
        "video_stream_count": len(vstreams),
    }
    return meta


def _rel(p: Path) -> str | None:
    try:
        return str(Path(p).resolve().relative_to(PROJECT_ROOT)).replace("\\", "/")
    except ValueError:
        return None


def seconds_to_timecode(sec: float) -> str:
    total_ms = int(round(sec * 1000))
    h, rem = divmod(total_ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d}.{ms:03d}"


def print_summary(meta: dict) -> None:
    v = meta["video"]
    a = meta["audio"]
    src = meta["source"]
    fps = v["avg_frame_rate"]
    print("=" * 66)
    print("METADATA EXTRACTION")
    print("=" * 66)
    print(f"  File           : {src['file_name']}  ({src['role']})")
    print(f"  Duong dan      : {src['path']}")
    print(f"  Kich thuoc     : {src['file_size_bytes']:,} bytes")
    print(f"  SHA256         : {src['sha256']}")
    print(f"  Container      : {meta['container']['format_name']}")
    print(f"  THOI LUONG     : {meta['duration_seconds']} s  ({meta['duration_timecode']})  <- do ffprobe, khong hardcode")
    print(f"  Do phan giai   : {v['resolution']}  (DAR {v['display_aspect_ratio']})")
    print(f"  FPS            : {v['avg_frame_rate_rational']}  = {fps:.6f}" if fps else "  FPS            : n/a")
    print(f"  Codec video    : {v['codec']} / {v['pix_fmt']} / profile {v['profile']}")
    print(f"  Bitrate tong   : {meta['container']['bit_rate_bps']} bps")
    print(f"  Audio streams  : {a['stream_count']}")
    for st in a["streams"]:
        print(f"    - #{st['index']} {st['codec']} {st['sample_rate_hz']} Hz, "
              f"{st['channels']} ch ({st['channel_layout']})")
    if a["stream_count"] == 0:
        print("    (video khong co audio)")
    print("=" * 66)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        prog="probe_video.py",
        description="Trich xuat metadata video bang ffprobe (thoi luong phat hien tu dong).",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    ap.add_argument("video", help="Duong dan toi file video.")
    ap.add_argument("--config", default=None, help="Duong dan config (mac dinh config/pipeline.json).")
    ap.add_argument("--out-dir", default=None, help="Thu muc ghi metadata JSON (mac dinh output/metadata).")
    ap.add_argument("--json-only", action="store_true", help="Chi in JSON ra stdout, khong in tom tat.")
    args = ap.parse_args(argv)

    try:
        cfg = load_config(Path(args.config) if args.config else None)
        video = resolve_video(args.video)
        meta = build_metadata(video, cfg)

        out_dir = Path(args.out_dir) if args.out_dir else PROJECT_ROOT / cfg["paths"]["metadata"]
        out_path = out_dir / f"{video.stem}.metadata.json"
        write_json(out_path, meta)

        if args.json_only:
            print(json.dumps(meta, indent=2, ensure_ascii=False))
        else:
            print_summary(meta)
            print(f"  -> Da ghi: {out_path}")
        return 0
    except PipelineError as exc:
        return fail(str(exc))
    except KeyboardInterrupt:
        return fail("Nguoi dung huy.", 130)


if __name__ == "__main__":
    raise SystemExit(main())
