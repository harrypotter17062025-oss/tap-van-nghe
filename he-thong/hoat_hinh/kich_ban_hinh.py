"""Ảnh kịch bản: tất cả cảnh trên một trang, có số cảnh và mốc giờ."""

from __future__ import annotations

import base64

import cv2
import numpy as np

from .canh import SHOTS
from .cau_hinh import ANH_DIR, AppError
from .dung_phim import Trang
from .tai_nguyen import font_css

PHAN = {0: "Mở đầu: lời dẫn và chia tay", 20: "Phiên khúc 1: khám phá miền đất mới", 28: "Đoạn dẫn 1: vượt thử thách",
        35: "Điệp khúc 1: kỷ niệm và nỗi nhớ", 46: "Phiên khúc 2: tiếp tục hành trình", 54: "Đoạn dẫn 2: thử thách và thành quả",
        60: "Điệp khúc 2: đường về nhà", 69: "Bridge: ga quê nhà", 74: "Điệp khúc cuối: đoàn viên",
        82: "Kết mở rộng: một năm cùng nhau", 89: "After credit"}
CSS = """body{margin:0;background:#fbf1dc;color:#4a2a1a;font-family:Montserrat;padding:48px;width:2320px}h1{font-size:60px;margin:0;color:#c93328}
.s{font-size:28px;margin:4px 0 0}h2{font-size:36px;margin:44px 0 18px;color:#6a3fa0;border-bottom:4px solid #e3cfa6;padding-bottom:8px}
.g{display:grid;grid-template-columns:repeat(5,440px);gap:26px 30px}img{width:440px;border-radius:9px;display:block}
h3{font-size:23px;margin:9px 0 1px;line-height:1.25}h3 b{background:#c93328;color:#fff;border-radius:7px;padding:0 9px;margin-right:9px}
p{margin:0;font-size:20px;line-height:1.3}.t{font-weight:700;color:#2f7f7b}"""


def _gio(x: float) -> str:
    return f"{int(x) // 60}:{x % 60:04.1f}".replace(".", ",")


def ve_kich_ban(dich) -> None:
    html = ""
    for i, (bat_dau, ket_thuc, _, _, _, _, loi, mo_ta) in enumerate(SHOTS):
        if i in PHAN:
            html += ("</div>" if i else "") + f"<h2>{PHAN[i]}</h2><div class=g>"
        path = ANH_DIR / f"{i + 1:03d}.png"
        if not path.exists():
            raise AppError(f"Chưa có ảnh cảnh {i + 1}. Chạy lệnh 'anh' trước.")
        anh = cv2.resize(cv2.imdecode(np.fromfile(path, np.uint8), 1), (440, 248), interpolation=cv2.INTER_AREA)
        data = base64.b64encode(cv2.imencode(".jpg", anh, [cv2.IMWRITE_JPEG_QUALITY, 90])[1]).decode()
        html += (f'<div><img src="data:image/jpeg;base64,{data}"><h3><b>{i + 1}</b>{mo_ta.replace("After credit ", "")}</h3>'
                 f'<p class=t>{_gio(bat_dau)} – {_gio(ket_thuc)}</p>{f"<p>{loi}</p>" if loi else ""}</div>')
    with Trang() as trang:
        trang.page.set_viewport_size({"width": 2416, "height": 1000})
        trang.page.set_content(f"<meta charset=utf8><style>{font_css()}{CSS}</style><h1>ĐI ĐỂ TRỞ VỀ</h1>"
                               f"<p class=s>Kịch bản hình, 5 phút, {len(SHOTS)} cảnh.</p>{html}</div>")
        trang.page.wait_for_timeout(1500)
        trang.page.screenshot(path=str(dich), type="jpeg", quality=88, full_page=True)
    print(f"Ảnh kịch bản: {dich}")
