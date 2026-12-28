"""Tien ich dung chung cho pipeline tai dung video.

Nguyen tac:
  * KHONG hardcode thoi luong video. Moi thoi luong deu doc tu ffprobe.
  * KHONG BAO GIO goi `convert` (tren Windows do la C:/Windows/system32/convert.exe,
    cong cu chuyen FAT->NTFS, khong phai ImageMagick).
  * KHONG BAO GIO ghi de file trong input/ hoac run preview da ton tai.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "pipeline.json"

# Thu muc source cua nguoi dung: CHI DOC.
READ_ONLY_DIRS = (
    PROJECT_ROOT / "input",
)


class PipelineError(RuntimeError):
    """Loi pipeline co thong diep huong dan nguoi dung."""


# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------

def load_config(path: Path | None = None) -> dict:
    cfg_path = Path(path) if path else CONFIG_PATH
    if not cfg_path.is_file():
        raise PipelineError(
            f"Khong tim thay file cau hinh: {cfg_path}\n"
            f"  -> Kiem tra lai repo, file config/pipeline.json phai ton tai."
        )
    try:
        with cfg_path.open("r", encoding="utf-8") as fh:
            return json.load(fh)
    except json.JSONDecodeError as exc:
        raise PipelineError(f"Cau hinh {cfg_path} khong phai JSON hop le: {exc}") from exc


# --------------------------------------------------------------------------
# FFmpeg / ffprobe
# --------------------------------------------------------------------------

def _candidate_dirs(cfg: dict) -> list[str]:
    ff = (cfg or {}).get("ffmpeg", {})
    dirs: list[str] = []
    if ff.get("bin_dir"):
        dirs.append(ff["bin_dir"])
    dirs.extend(ff.get("extra_search_dirs") or [])
    return dirs


def find_tool(name: str, cfg: dict | None = None) -> str:
    """Tra ve duong dan tuyet doi toi ffmpeg/ffprobe, hoac bao loi ro rang.

    Thu tu tim: PATH -> config.ffmpeg.bin_dir -> config.ffmpeg.extra_search_dirs.
    """
    if name == "convert":  # chot an toan
        raise PipelineError(
            "TU CHOI goi 'convert': tren Windows do la C:/Windows/system32/convert.exe "
            "(chuyen FAT->NTFS), khong phai ImageMagick."
        )

    found = shutil.which(name)
    if found:
        return found

    exe = name + (".exe" if os.name == "nt" else "")
    for d in _candidate_dirs(cfg or {}):
        cand = Path(d) / exe
        if cand.is_file():
            return str(cand)

    raise PipelineError(
        f"Khong tim thay '{name}'.\n"
        f"  - Khong co trong PATH.\n"
        f"  - Khong co trong cac thu muc o config/pipeline.json -> ffmpeg.bin_dir / extra_search_dirs.\n"
        f"  Cach khac phuc:\n"
        f"    1) Cai dat:  winget install --id Gyan.FFmpeg -e\n"
        f"    2) Mo shell MOI (winget vua sua PATH), hoac\n"
        f"    3) Dien duong dan tuyet doi thu muc bin vao config/pipeline.json -> ffmpeg.bin_dir"
    )


def run_tool(argv: list[str], *, what: str) -> subprocess.CompletedProcess:
    try:
        proc = subprocess.run(argv, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as exc:
        raise PipelineError(f"Khong chay duoc {what}: {exc}") from exc
    if proc.returncode != 0:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-15:]
        raise PipelineError(
            f"{what} that bai (exit {proc.returncode}):\n  " + "\n  ".join(tail)
        )
    return proc


def ffmpeg_version(cfg: dict) -> str:
    exe = find_tool("ffmpeg", cfg)
    proc = run_tool([exe, "-version"], what="ffmpeg -version")
    return (proc.stdout or "").splitlines()[0].strip()


# --------------------------------------------------------------------------
# Video / file helpers
# --------------------------------------------------------------------------

def parse_rational(value: str | None) -> float | None:
    """'30000/1001' -> 29.97002997...  Tra ve None neu khong hop le."""
    if not value:
        return None
    try:
        if "/" in value:
            num, den = value.split("/", 1)
            den_f = float(den)
            if den_f == 0:
                return None
            return float(num) / den_f
        return float(value)
    except (TypeError, ValueError):
        return None


def sha256_file(path: Path, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def assert_not_readonly_target(path: Path) -> None:
    """Chan moi thao tac GHI vao input/ (source cua nguoi dung)."""
    target = Path(path).resolve()
    for ro in READ_ONLY_DIRS:
        try:
            target.relative_to(ro.resolve())
        except ValueError:
            continue
        raise PipelineError(
            f"TU CHOI ghi vao {target}: '{ro.name}/' la thu muc source cua nguoi dung, CHI DOC.\n"
            f"  Pipeline khong bao gio sua/xoa/ghi de file o day."
        )


def resolve_video(arg: str) -> Path:
    p = Path(arg)
    if not p.is_absolute():
        p = (Path.cwd() / p).resolve()
    if not p.exists():
        raise PipelineError(
            f"Khong tim thay video: {p}\n"
            f"  - Dat video goc vao: {PROJECT_ROOT / 'input' / 'video'}\n"
            f"  - Hoac sinh fixture kiem thu: python scripts/make_test_video.py --duration 307"
        )
    if not p.is_file():
        raise PipelineError(f"Duong dan khong phai file: {p}")
    if p.stat().st_size == 0:
        raise PipelineError(f"File rong (0 byte): {p}")
    return p


def is_fixture(video: Path) -> bool:
    """Fixture = nam trong tests/fixtures/ hoac ten bat dau bang 'fixture_'."""
    v = Path(video).resolve()
    fixtures_dir = (PROJECT_ROOT / "tests" / "fixtures").resolve()
    try:
        v.relative_to(fixtures_dir)
        return True
    except ValueError:
        pass
    return v.name.startswith("fixture_")


def new_run_id(prefix: str = "run") -> str:
    return f"{prefix}_{_dt.datetime.now().strftime('%Y%m%d-%H%M%S')}"


def utc_now_iso() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def milestones(duration: float, interval: float) -> list[float]:
    """Cac moc thoi gian moi `interval` giay tu t=0 den het video.

    Khong bao gio sinh moc >= duration. Thoi luong LUON do ffprobe cung cap.
    """
    if interval <= 0:
        raise PipelineError(f"interval phai > 0, nhan duoc {interval}")
    if duration <= 0:
        raise PipelineError(f"Thoi luong video khong hop le: {duration}")
    out: list[float] = []
    t = 0.0
    while t < duration:
        out.append(round(t, 3))
        t += interval
    return out


def write_json(path: Path, data: dict) -> None:
    assert_not_readonly_target(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, indent=2, ensure_ascii=False)
        fh.write("\n")


def fail(msg: str, code: int = 1) -> "int":
    print(f"\n[LOI] {msg}\n", file=sys.stderr)
    return code
