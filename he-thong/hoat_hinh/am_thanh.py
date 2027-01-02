"""Âm thanh của phim: lời dẫn AI, tiếng động tổng hợp và beat của người dùng, khớp nhịp với hình.

Mốc nối bên dưới đo từ đúng bản beat của dự án (96 nhịp/phút, ô nhịp 2,5 giây, dài 220,8 giây).
Đổi bản nhạc khác thì phải đo lại, nên chương trình dừng nếu độ dài không khớp.
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np

from tap_van_nghe.media import AUDIO_EXT

from .cau_hinh import INPUT_DIR, TAM_DIR, AppError
from .canh import SHOTS
from .tai_nguyen import giong_doc

SR = 48000
DAI_BEAT = 220.8        # giây, để nhận ra đúng bản nhạc
VAO_NHAC = 11.853       # beat bắt đầu ở giây này của phim; câu hát đầu rơi vào giây 30
HET_TIENG_TAU = 16.1    # 16,1 giây đầu của file beat là tiếng ga tàu và còi, không có nhạc: bỏ
TRONG_VAO = 58.147      # trống vào (giây của beat) = 1:10 của phim
DIEP_KHUC_CUOI = 186.25
# Bài gốc giữ nguyên tới hết điệp khúc cuối, rồi nối 28 ô nhịp không lời cho đoạn kết và after credit.
DOAN = [(0, DIEP_KHUC_CUOI + 30), (TRONG_VAO, TRONG_VAO + 30), (TRONG_VAO, TRONG_VAO + 10), (DIEP_KHUC_CUOI, None)]

LOI = [  # (lời, giây bắt đầu, dài tối đa, vai)
    ("Có những chuyến đi, đưa ta đến những chân trời mới.", 4.1, 5.6, "dan"),
    ("Có những hành trình, giúp ta lớn lên từng ngày.", 10.1, 5.6, "dan"),
    ("Nhưng dù đi xa đến đâu, quê nhà vẫn là nơi bắt đầu.", 16.0, 5.9, "dan"),
    ("Đi cẩn thận con nhé!", 22.05, 1.15, "me"),
    ("Và gia đình, mãi là nơi ta muốn trở về.", 23.25, 3.8, "dan"),
    ("Nhớ về sớm nhé con!", 27.1, 1.3, "bo"),
]
NGHI_GIUA_CAU = 1.0     # giây nghỉ ở dấu ba chấm, khi dùng bản thu của người dùng
# Model chỉ có một giọng nữ; các vai khác đổi (hệ số cao độ, hệ số âm sắc).
VAI = {"dan": (.51, .89), "bo": (.62, .92), "me": (.96, 1.0)}


def tim_beat() -> Path:
    files = sorted(p for p in (INPUT_DIR / "AUDIO").glob("*") if p.suffix.lower() in AUDIO_EXT)
    if len(files) != 1:
        raise AppError(f"Cần đúng một file beat trong 01_INPUT/AUDIO, hiện có {len(files)}.")
    return files[0]


def _doc_loi_thu(so_ve: int) -> list[np.ndarray] | None:
    """Lời dẫn người dùng thu ở 01_INPUT/HOAT_HINH/loi-dan.*, cắt thành từng vế theo các quãng nghỉ dài nhất."""
    path = next((p for p in sorted((INPUT_DIR / "HOAT_HINH").glob("loi-dan.*")) if p.suffix.lower() in AUDIO_EXT), None)
    if path is None:
        print("Không có 01_INPUT/HOAT_HINH/loi-dan.wav, dùng giọng đọc AI cho lời dẫn.")
        return None
    result = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                            capture_output=True)
    if result.returncode:
        raise AppError(f"Không đọc được {path.name}.")
    x = np.frombuffer(result.stdout, np.float32).astype(float)
    o = SR // 100
    muc = np.sqrt((x[:len(x) // o * o].reshape(-1, o) ** 2).mean(1))
    co = np.where(muc > np.percentile(muc, 95) * .035)[0]
    khe = np.diff(co)
    cat = np.sort(np.argsort(khe)[::-1][:so_ve - 1])
    if len(khe) < so_ve - 1 or khe[cat].min() < 25:
        raise AppError(f"{path.name}: cần {so_ve} vế cách nhau ít nhất 0,25 giây, đúng thứ tự trong kịch bản.")
    dau, cuoi = [co[0], *co[cat + 1]], [*co[cat], co[-1]]
    ve = []
    for a, b in zip(dau, cuoi):
        y = x[max(0, a - 4) * o:(b + 9) * o].copy()
        y[:o] *= np.linspace(0, 1, o)
        y[-5 * o:] *= np.linspace(1, 0, 5 * o) ** 1.5
        ve.append(y)
    return ve


def _doc_beat(path: Path) -> np.ndarray:
    result = subprocess.run(["ffmpeg", "-v", "error", "-nostdin", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                            capture_output=True)
    if result.returncode:
        raise AppError(f"Không đọc được {path.name}.")
    beat = np.frombuffer(result.stdout, np.float32).reshape(-1, 2).astype(float)
    if abs(len(beat) / SR - DAI_BEAT) > .3:
        raise AppError(f"{path.name} dài {len(beat) / SR:.1f} giây, khác bản {DAI_BEAT} giây đã đo nhịp. "
                       "Cần đo lại các mốc trong am_thanh.py để cảnh khớp nhạc.")
    return beat


def _noi_beat(beat: np.ndarray, n: int) -> np.ndarray:
    song, pos, x, truoc_trong = np.zeros((n, 2)), VAO_NHAC, int(.03 * SR), .014
    cuoi = len(DOAN) - 1
    for j, (a, b) in enumerate(DOAN):
        b = len(beat) / SR if b is None else b - truoc_trong
        a -= truoc_trong if j else 0
        seg = beat[int(a * SR) - (x if j else 0):int(b * SR)].copy()
        if j:
            seg[:x] *= np.sin(np.linspace(0, np.pi / 2, x))[:, None]
        if j < cuoi:
            seg[-x:] *= np.cos(np.linspace(0, np.pi / 2, x))[:, None]
        i = int(round(pos * SR)) - (x if j else 0)
        seg = seg[:n - i]
        song[i:i + len(seg)] += seg
        pos += b - a
    # Đoạn chưa có trống và đoạn bridge rất nhỏ nên được nâng lên (dB theo giây của beat).
    db = np.interp(np.arange(n) / SR - VAO_NHAC, [0, .8, 10, 13, 27.5, 30, 56.8, 57.95, 163.3, 163.8, 183.2, 183.6],
                   [-6, 7, 6, 1, 1, 7, 7.5, 0, 0, 9, 9, 0])
    song *= np.interp(np.arange(n) / SR, [VAO_NHAC + HET_TIENG_TAU, VAO_NHAC + HET_TIENG_TAU + .06], [0, 1])[:, None]
    return song * (10 ** (db / 20))[:, None]


def lam_am_thanh(dich: Path) -> None:
    try:
        import pyworld as pw
        import sherpa_onnx as so
        import soundfile as sf
        from scipy.signal import butter, fftconvolve, resample_poly, sosfilt
    except ImportError as exc:
        raise AppError(f"Thiếu thư viện âm thanh ({exc}). Hãy chạy bằng 3-LAM-HOAT-HINH.cmd (uv run --group hoat-hinh ...).") from exc

    beat = _doc_beat(tim_beat())
    n = int(SHOTS[-1][1] * SR)
    giay = np.arange(n) / SR
    rng = np.random.default_rng(4)
    lop = {"fx": np.zeros(n), "piano": np.zeros(n), "loi": np.zeros(n)}

    def dat(ten, x, t, muc=1.0):
        i = int(t * SR)
        x = x[:n - i]
        lop[ten][i:i + len(x)] += x * muc

    def loc(x, kieu, tan_so, bac=2):
        return sosfilt(butter(bac, tan_so, kieu, fs=SR, output="sos"), x)

    def on():
        return rng.normal(0, 1, n)

    def vien(dai, vao, ra):
        e, a, r = np.ones(dai), int(vao * SR), int(ra * SR)
        e[:a] = np.linspace(0, 1, a)
        e[-r:] *= np.linspace(1, 0, r) ** 1.5
        return e

    def hz(not_nhac):
        return 440 * 2 ** ((not_nhac - 69) / 12)

    def dan_piano(f, dai=3.2, muc=1.0):
        t = np.arange(int(dai * SR)) / SR
        x = sum(np.sin(2 * np.pi * f * h * np.sqrt(1 + .0003 * h * h) * t) * a * np.exp(-t * (1.1 + .55 * h))
                for h, a in enumerate([1, .45, .22, .12, .06], 1))
        return x * muc * np.minimum(1, t / .006)

    # --- Piano tự soạn cho 28 giây đầu, trước khi beat vào (Sol trưởng như bài hát) ---
    hop_am = [(43, 55, 59, 62, 67), (42, 54, 57, 62, 66), (40, 52, 55, 59, 64), (48, 55, 60, 64, 67), (50, 54, 57, 62, 66),
              (43, 55, 59, 62, 67), (47, 54, 59, 62, 66), (40, 52, 55, 59, 64), (48, 55, 60, 64, 67), (47, 55, 59, 62, 67),
              (48, 55, 60, 64, 67), (50, 54, 57, 62, 66)]
    for b, (c, giai_dieu) in enumerate(zip(hop_am, (74, 78, 79, 76, 74, 79, 78, 76, 79, 74, 76, 78))):
        t = b * 2.4
        dat("piano", dan_piano(hz(c[0]), 4, .8), t)
        for k, m in enumerate(c[1:]):
            dat("piano", dan_piano(hz(m), 3, .38), t + .24 * (k + 1) + rng.normal(0, .008))
        dat("piano", dan_piano(hz(giai_dieu), 3, .5), t + .98)

    # --- Tiếng động: gió, chim, tàu ---
    gio = loc(on(), "band", [150, 900]) * (.6 + .4 * np.sin(2 * np.pi * giay / 5))
    dat("fx", gio * np.interp(giay, [0, 1, 5, 9, 10, 22, 24, 28, 33, 37.4, 38, 42, 50, 51, 60],
                              [0, 1, .7, .5, .35, .35, .5, .6, .2, .15, .9, .7, .4, .03, .03]), 0, .05)

    def chim():
        d = rng.uniform(.07, .14)
        t = np.arange(int(d * SR)) / SR
        f = rng.uniform(2900, 4300) + rng.choice([-1, 1]) * 1100 * t / d + 260 * np.sin(2 * np.pi * 28 * t)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * t / d) ** 1.5

    for t0 in (.5, 1.25, 2.0, 2.7, 3.5, 15.4, 23.4, 24.9, 26.4, 176.4, 179.0, 187.4, 189.6, 193.2):
        for k in range(rng.integers(3, 6)):
            dat("fx", chim(), t0 + k * .15 + rng.uniform(0, .03), .05 if t0 < 4 else .028)

    def am_i(t0, dai, duong, muc):
        m = int(dai * SR)
        dat("fx", loc(rng.normal(0, 1, m), "low", 170, 3) * np.interp(np.arange(m) / SR, *duong), t0, muc)

    def banh_tau(t, muc):
        m = int(.09 * SR)
        k = np.arange(m) / SR
        for tre in (0, .087):
            dat("fx", (loc(rng.normal(0, 1, m), "band", [250, 1600]) * 1.2 + np.sin(2 * np.pi * 95 * k)) * np.exp(-k * 45), t + tre, muc)

    # Chỉ có ở đoạn nhà ga, giữ thật nhỏ để không lấn giọng hát. Đoạn mở đầu không có tiếng tàu; cả phim không có còi.
    am_i(174.9, 9.4, ([0, 1, 6, 9.4], [0, 1, .8, 0]), .4)
    t = 175.2
    while t < 187:
        banh_tau(t, .07 * min(1, (188 - t) / 5))
        t += .3125 * (2 if t < 182 else 2 + (t - 182) * .25)
    dat("fx", loc(on(), "band", [150, 900]) * np.interp(giay, [0, 174.8, 176.5, 193, 196], [0, 0, 1, 1, 0]), 0, .03)
    # Hợp âm kết cho hình cuối phim.
    cuoi = 298.103  # nốt kết của beat
    for i, m in enumerate((55, 59, 62, 67, 71, 74)):
        dat("fx", dan_piano(hz(m), 3.6, .5), cuoi + .02 + i * .05, .2)
    for i, m in enumerate((79, 83, 86, 91, 95)):
        dat("fx", dan_piano(hz(m), 1.8, .4), cuoi + .5 + i * .09, .12)

    # --- Lời dẫn và lời thoại ---
    model = giong_doc()
    may_doc = so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(
        model=str(model / "vi_VN-vais1000-medium.onnx"), tokens=str(model / "tokens.txt"),
        data_dir=str(model / "espeak-ng-data"), noise_scale=.5), num_threads=2)))

    def doc(loi, toc_do, cao_do, am_sac):
        a = may_doc.generate(loi, speed=toc_do)
        x, sr = np.array(a.samples, np.float64), a.sample_rate
        co_tieng = np.where(np.abs(x) > .012)[0]
        if not len(co_tieng):
            raise AppError(f"Không đọc được câu: {loi}")
        x = x[max(0, co_tieng[0] - 400):co_tieng[-1] + 1200]
        f, t = pw.harvest(x, sr, f0_floor=90, f0_ceil=500)
        pho, hoi = pw.cheaptrick(x, f, t, sr), pw.d4c(x, f, t, sr)
        so_o = pho.shape[1]
        goc = np.clip(np.arange(so_o) / am_sac, 0, so_o - 1)
        i = goc.astype(int)
        r, j = goc - i, np.minimum(i + 1, so_o - 1)
        pho = np.exp(np.log(pho[:, i]) * (1 - r) + np.log(pho[:, j]) * r)
        hoi = hoi[:, i] * (1 - r) + hoi[:, j] * r
        tb = np.exp(np.log(f[f > 0]).mean())
        f = np.where(f > 0, tb * cao_do * (np.maximum(f, 1) / tb) ** .95, 0)
        return resample_poly(pw.synthesize(f, np.ascontiguousarray(pho), np.ascontiguousarray(hoi), sr), SR, sr)

    def lam_ro(x):
        """Bớt đục, thêm độ rõ phụ âm và nén nhẹ để nghe được trên loa hội trường."""
        x = x / np.sqrt((x[np.abs(x) > .02] ** 2).mean()) * .13
        x = loc(x, "high", 105, 3)
        x = x - .32 * loc(x, "band", [220, 480], 1)
        x = x + .85 * loc(x, "band", [2200, 4800], 1) + .9 * loc(x, "high", 5500)
        e = np.sqrt(fftconvolve(x ** 2, np.ones(1440) / 1440, "same").clip(1e-9))
        x = x * (np.maximum(e, .025) / .12) ** -.45
        x = x / np.sqrt((x[np.abs(x) > .02] ** 2).mean()) * .17
        return np.tanh(x * 1.6) / 1.6 * 1.2

    def can_am(x):
        """Bản thu của người dùng: giữ nguyên chất giọng trầm, chỉ cân độ lớn và thêm chút rõ cho loa hội trường."""
        x = loc(x / np.sqrt((x[np.abs(x) > .02] ** 2).mean()) * .13, "high", 70)
        x = x + .35 * loc(x, "band", [2200, 4800], 1)
        e = np.sqrt(fftconvolve(x ** 2, np.ones(4800) / 4800, "same").clip(1e-9))
        x = x * (np.maximum(e, .04) / .12) ** -.3
        x = x / np.sqrt((x[np.abs(x) > .02] ** 2).mean()) * .17
        return np.tanh(x * 1.6) / 1.6 * 1.2

    ban_thu = _doc_loi_thu(2 * sum(vai == "dan" for *_, vai in LOI))
    for loi, bat_dau, toi_da, vai in LOI:
        if vai == "dan" and ban_thu:
            hai_ve, ban_thu = ban_thu[:2], ban_thu[2:]
            dai_ve = sum(map(len, hai_ve)) / SR
            if dai_ve + .3 > toi_da:
                raise AppError(f"Câu thu \"{loi}\" dài {dai_ve:.1f} giây, chỗ trống trên hình là {toi_da} giây.")
            nghi = min(NGHI_GIUA_CAU, toi_da - dai_ve)
            x = can_am(np.concatenate([hai_ve[0], np.zeros(int(nghi * SR)), hai_ve[1]]))
            dat("loi", x, bat_dau)
            print(f"dẫn (bản thu): {bat_dau:.1f}-{bat_dau + len(x) / SR:.1f}s")
            continue
        if vai == "dan":  # đọc từng vế, nghỉ ở giữa như dấu ba chấm trong kịch bản
            toc_do = .47  # chậm rãi; chỉ nhanh lên khi câu dài hơn chỗ trống trên hình
            while sum(map(len, hai_ve := [doc(ve, toc_do, *VAI[vai]) for ve in loi.split(", ")])) / SR > toi_da - .35:
                toc_do *= 1.05
            nghi = min(.9, max(.3, toi_da - sum(map(len, hai_ve)) / SR))
            x = np.concatenate([hai_ve[0], np.zeros(int(nghi * SR)), hai_ve[1]])
        else:
            toc_do = .95
            while len(x := doc(loi, toc_do, *VAI[vai])) / SR > toi_da:
                toc_do *= 1.06
        dat("loi", lam_ro(x), bat_dau)
        print(f"{vai}: {bat_dau:.1f}-{bat_dau + len(x) / SR:.1f}s, tốc độ {toc_do:.2f}")

    # --- Trộn: nhạc tự nhỏ lại khi có lời ---
    m = int(1.3 * SR)
    vang = np.exp(-np.arange(m) / SR * 5) * rng.normal(0, 1, m)
    vang /= np.sqrt((vang ** 2).sum())

    def uot(x, muc):
        return x + muc * fftconvolve(x, vang)[:n]

    loi_, fx = lop["loi"], lop["fx"]
    co_loi = np.clip(np.sqrt(fftconvolve(loi_ ** 2, np.ones(9600) / 9600, "same").clip(0)) / .05, 0, 1)
    piano = lop["piano"] * np.interp(giay, [0, 27.9, 29.2], [1, 1, 0])
    piano *= .3 / np.abs(piano).max()
    kenh = [uot(piano, muc_p) * (1 - .68 * co_loi) + uot(f, muc_f) * (1 - .27 * co_loi) + uot(loi_, .02)
            for muc_p, f, muc_f in ((.35, fx, .15), (.3, np.roll(fx, 300), .2))]
    ra = np.stack(kenh, 1) * .6 + _noi_beat(beat, n) * (1 - .45 * co_loi)[:, None]
    het = n / SR
    ra *= np.interp(giay, [0, .4, het - .6, het], [0, 1, 1, 0])[:, None]
    tho = TAM_DIR / "tho.wav"
    sf.write(tho, ra, SR, subtype="FLOAT")
    if subprocess.run(["ffmpeg", "-v", "error", "-y", "-nostdin", "-i", str(tho), "-af",
                       "alimiter=limit=0.86:attack=4:release=80:level=false", "-ar", str(SR), str(dich)]).returncode:
        raise AppError("ffmpeg gặp lỗi khi trộn âm thanh.")
    print(f"Âm thanh: {dich}")
