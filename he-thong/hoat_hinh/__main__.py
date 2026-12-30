"""Lệnh: python -m hoat_hinh tat-ca | anh | canh | am-thanh | ghep | kich-ban"""

from __future__ import annotations

import argparse
import sys

from tap_van_nghe.media import check_tools

from .cau_hinh import ANH_DIR, CLIP_DIR, DRAFT_DIR, TAM_DIR, TEN_FILM, AppError, tao_thu_muc


def run() -> None:
    parser = argparse.ArgumentParser(description="Dựng phim hoạt hình 'Đi để trở về'.")
    parser.add_argument("viec", choices=("tat-ca", "anh", "canh", "am-thanh", "ghep", "kich-ban"))
    parser.add_argument("canh", nargs="*", type=int, help="số cảnh cần vẽ lại; bỏ trống thì chỉ vẽ cảnh còn thiếu")
    parser.add_argument("--luong", type=int, default=1, help="số cảnh vẽ cùng lúc; tăng thì nhanh hơn nhưng tốn RAM")
    args = parser.parse_args()
    check_tools()
    tao_thu_muc()
    from .canh import SHOTS
    from . import dung_phim

    so = len(SHOTS)
    if any(not 1 <= n <= so for n in args.canh):
        raise AppError(f"Số cảnh phải từ 1 đến {so}.")
    # Cảnh sau hoà vào từ khung cuối của cảnh trước, nên sửa cảnh n thì vẽ lại cả n+1.
    chon = sorted({n - 1 for n in args.canh} | {n for n in args.canh if n < so})
    am = TAM_DIR / "tieng.wav"
    if args.viec in ("tat-ca", "anh"):
        dung_phim.chay(dung_phim.ve_anh, [n - 1 for n in args.canh] or
                       [i for i in range(so) if not (ANH_DIR / f"{i + 1:03d}.png").exists()], args.luong)
    if args.viec in ("tat-ca", "am-thanh"):
        from .am_thanh import lam_am_thanh
        lam_am_thanh(am)
    if args.viec in ("tat-ca", "canh"):
        dung_phim.chay(dung_phim.ve_clip, chon or
                       [i for i in range(so) if not (CLIP_DIR / f"{i + 1:03d}.mp4").exists()], args.luong)
    if args.viec in ("tat-ca", "ghep"):
        if not am.exists():
            raise AppError("Chưa có âm thanh. Chạy lệnh 'am-thanh' trước.")
        dung_phim.ghep(am, DRAFT_DIR / f"{TEN_FILM}.mp4")
    if args.viec in ("tat-ca", "kich-ban"):
        from .kich_ban_hinh import ve_kich_ban
        ve_kich_ban(DRAFT_DIR / "kich-ban-hinh-5-phut.jpg")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    try:
        run()
    except AppError as exc:
        print(f"LỖI: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nĐã dừng. Chạy lại sẽ làm tiếp các cảnh còn thiếu.", file=sys.stderr)
        return 130
    return 0


if __name__ == "__main__":
    sys.exit(main())
