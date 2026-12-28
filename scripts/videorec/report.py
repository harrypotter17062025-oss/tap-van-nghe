"""Sinh trang HTML tĩnh để xem preview (mở trực tiếp bằng trình duyệt)."""
from __future__ import annotations

from html import escape
from pathlib import Path
from urllib.parse import quote

from .timeline import timecode

STYLE = """
body{font:14px/1.45 system-ui,Segoe UI,sans-serif;margin:0;padding:24px;background:#111418;color:#e8eaed}
a{color:#8ab4f8}h1{margin:0 0 4px}h2{margin:32px 0 6px;font-size:18px}
small,.meta,figcaption{color:#9aa0a6}
nav{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0}
nav a{padding:2px 8px;border:1px solid #3c4043;border-radius:4px;text-decoration:none}
.tag{display:inline-block;padding:2px 8px;border-radius:4px;font-weight:600;font-size:12px;margin:8px 0 6px}
.source{background:#1e3a5f;color:#aecbfa}.design{background:#4a2b5e;color:#e9c8ff}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:10px}
figure{margin:0}img{width:100%;height:auto;border-radius:4px;display:block;background:#000}
.empty{color:#9aa0a6;font-style:italic}
"""


def _figure(href: str, caption: str) -> str:
    url = quote(href)
    return (f'<figure><a href="{url}" target="_blank"><img loading="lazy" src="{url}" '
            f'alt="{escape(caption)}"></a><figcaption>{escape(caption)}</figcaption></figure>')


def render(run: dict, up: str, extra: str = "") -> str:
    """`up` là tiền tố từ trang HTML tới thư mục preview/."""
    video = run["video"]
    audio = ", ".join(
        f"{a['codec']} {a['sample_rate']}Hz {a['channels']}ch" for a in video["audio_streams"]
    ) or "không có"
    parts = [
        '<!doctype html><html lang="vi"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>Preview {escape(video['file'])}</title><style>{STYLE}</style></head><body>",
        f"<h1>{escape(video['file'])}</h1>",
        f"<div class='meta'>{timecode(video['duration'], ':')} ({video['duration']:.2f}s) · "
        f"{video['width']}×{video['height']} · {video['fps']} fps · "
        f"{escape(str(video['video_codec']))} · audio: {escape(audio)}<br>"
        f"Run {escape(run['run_id'])} · {run['type']} · {len(run['segments'])} đoạn · "
        f"{run['frame_count']} ảnh {run['type']}</div>",
        extra,
        "<nav>",
    ]
    parts += [f"<a href='#s{s['id']}'>{s['id']}</a>" for s in run["segments"]]
    parts.append("</nav>")
    for segment in run["segments"]:
        notes = []
        if segment["scene_changes"]:
            times = ", ".join(timecode(t, ":") for t in segment["scene_changes"])
            notes.append(f"Chuyển cảnh: {times}")
        if segment["low_variation"]:
            notes.append("Đoạn ít thay đổi: các ảnh gần giống nhau do chính video gốc")
        parts.append(
            f"<section id='s{segment['id']}'><h2>{segment['id']} "
            f"<small>{timecode(segment['start'], ':')} → {timecode(segment['end'], ':')}</small></h2>"
            f"<div class='meta'>{escape(' · '.join(notes))}</div>"
            "<span class='tag source'>SOURCE · trích từ video gốc</span><div class='grid'>"
        )
        parts += [_figure(up + f["path"], f"{f['timecode']} · {f['file']}")
                  for f in segment["frames"]]
        parts.append("</div>")
        if not segment["frames"]:
            parts.append("<p class='empty'>Không có khung hình mới trong đoạn này.</p>")
        parts.append("<span class='tag design'>DESIGN · đồ họa mới</span>")
        if segment.get("designs"):
            parts.append("<div class='grid'>")
            parts += [_figure(up + d["path"], d["file"]) for d in segment["designs"]]
            parts.append("</div>")
        else:
            parts.append("<p class='empty'>Chưa có phương án thiết kế.</p>")
        parts.append("</section>")
    parts.append("</body></html>")
    return "".join(parts)


def write_run_page(run_dir: Path, run: dict) -> None:
    (run_dir / "index.html").write_text(render(run, "../"), encoding="utf-8")


def write_main_index(preview_dir: Path) -> Path:
    """preview/index.html: hiển thị run mới nhất và liên kết tới các run cũ.

    Đây là file dẫn xuất, được dựng lại sau mỗi lần chạy; dữ liệu run không bị sửa.
    """
    from .preview import load_runs

    runs = load_runs(preview_dir)
    path = preview_dir / "index.html"
    if not runs:
        return path
    links = " · ".join(
        f"<a href='{quote(r['run_id'])}/index.html'>{escape(r['run_id'])}</a>"
        for r in reversed(runs)
    )
    extra = f"<p class='meta'>Đang hiển thị run mới nhất. Tất cả run: {links}</p>"
    path.write_text(render(runs[-1], "", extra), encoding="utf-8")
    return path
