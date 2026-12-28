# LỊCH SỬ DỰ ÁN

Quy định ghi: chỉ nối thêm vào cuối file (ví dụ `cat >>`). Không sửa, không xoá bản ghi cũ, không ghi lại cả file. Đây là kho công khai: không ghi email, tên người hay thông tin riêng.

Mỗi bản ghi gồm: ngày giờ, phiên, task, file tạo/sửa/di chuyển, kết quả, kiểm thử và bằng chứng, lỗi/giới hạn, quyết định đã được duyệt, task tiếp theo.

---

## 2026-12-28 20:46 — Execution A

**Task:** Tạo khung thư mục mới, chặn dữ liệu riêng khỏi git, mở file lịch sử.

**Hiện trạng trước khi sửa** (HEAD `4d9a210`)
- 26 mục xoá đã stage (`git diff --cached --name-status`): file trong `analysis/`, `assets/`, `config/`, `generated/`, `input/`, `output/`, `preview/`, `scripts/`, cùng `config.json` và `vr.cmd`.
- `README.md` đã sửa, chưa commit.
- File mới chưa commit: `he-thong/`, `1-XEM-THU.cmd`, `2-LAM-VIDEO.cmd`, `kich-ban/`, `input/`, `output/`, `preview/`, `.gitignore`, `.gitattributes`.
- Phiên tạo các thay đổi trên: **chưa xác định**. Không phải Execution A.

**File tạo/sửa/di chuyển**
- Sửa: `.gitignore` (thêm luật cho `01_INPUT/`, `03_PREVIEW/02_CAPTURE/`, `04_OUTPUT/`; giữ nguyên luật cũ).
- Tạo: `.gitkeep` trong `01_INPUT/VIDEO`, `01_INPUT/IMAGES`, `01_INPUT/AUDIO`, `02_KICH_BAN`, `03_PREVIEW/01_TEMPLATE`, `03_PREVIEW/02_CAPTURE`, `04_OUTPUT`.
- Tạo: `LICH_SU_DU_AN.md`.
- Di chuyển, xoá, commit, push: không có.

**Kết quả:** khung thư mục đích đã có. Lúc khảo sát (20:43), chương trình vẫn đọc và ghi theo đường dẫn cũ (`input/`, `kich-ban/`, `preview/`, `output/`).

**Kiểm thử và bằng chứng**
- `git check-ignore -q --no-index` trên 30 đường dẫn mẫu: 16 đường dẫn phải chặn đều bị chặn, 14 đường dẫn phải giữ đều không bị chặn.
- `python -m unittest discover -s tests -v` (chạy trong `he-thong/` bằng Python của `.venv`): 4/4 OK, exit 0. Chạy lúc phiên B đang sửa code.

**Lỗi/giới hạn**
- Ảnh mẫu `03_PREVIEW/01_TEMPLATE/*.jpg` không bị chặn: nếu cắt từ video gốc thì có thể lộ lên kho công khai.
- Video `.mp4` trong `04_OUTPUT/` vẫn đưa lên git được, theo quy ước cũ của `output/`.
- Lệnh khoá phạm vi và việc viết `CLAUDE.md` do Orchestrator chuyển lại, Execution A chưa nhận trực tiếp từ người dùng.
- `CLAUDE.md` chưa tạo: chờ người dùng đồng ý trực tiếp.

**Quyết định đã được duyệt:** chưa có duyệt nào cho xoá, di chuyển, commit, push.

**Task tiếp theo:** lập bảng di chuyển và xoá để trình duyệt; viết README.

## 2026-12-28 20:48 — Execution B

**Task:** Ban đầu: Preview/Template/Capture. Dừng theo lệnh thu hẹp phạm vi về BASE (Orchestrator chuyển lại). BASE: bản nháp Skill, trỏ đường dẫn sang thư mục mới, kiểm tra kỹ thuật tối thiểu.

**File sửa**
- `he-thong/tap_van_nghe/config.py`: đường dẫn sang `01_INPUT`, `02_KICH_BAN`, `03_PREVIEW/{01_TEMPLATE,02_CAPTURE}`, `04_OUTPUT`.
- `he-thong/tap_van_nghe/capture.py`, `__main__.py`: bỏ lệnh xóa toàn bộ thư mục capture, thay bằng mỗi lần chụp một `RUN_xxx` mới (nếu chỉ đổi đường dẫn thì kết quả cũ sẽ bị xóa); sửa câu thông báo.
- `media.py`, `script.py`, `tests/test_render.py`: chỉ đổi đường dẫn và câu chữ.
- `1-XEM-THU.cmd`, `2-LAM-VIDEO.cmd`: chỉ đổi thư mục được mở sau khi chạy.

**File tạo**
- Bản sao 3 mẫu cũ vào `03_PREVIEW/01_TEMPLATE/`, bản sao kịch bản vào `02_KICH_BAN/kich-ban.txt`. Bản gốc trong `preview/`, `kich-ban/` giữ nguyên.
- `he-thong/skill-nhap/video-production/SKILL.md` (nháp, chưa đặt vào `.claude/`).
- Dở dang, CHƯA KIỂM THỬ (backlog): `he-thong/xem_truoc/` (`__init__.py`, `__main__.py`, `run.py`, `video.py`, `designs.py`). Bốn mẫu nháp của tôi đã chuyển từ `01_TEMPLATE` sang `xem_truoc/mau-nhap/`, nên lệnh `xem_truoc` hiện không tìm thấy mẫu.
- `he-thong/pyproject.toml`, `uv.lock`: đã thêm `pillow` (cho phần dở dang).

**Kiểm thử và bằng chứng** (chỉ dữ liệu giả trong `he-thong/.tam/`, đã dọn)
- `unittest discover -s tests -v`: 4/4 OK. `uv lock --check` đạt. ffmpeg/ffprobe 9.1.
- 8 đường dẫn mới đều tồn tại; nạp được 3 mẫu.
- `01_INPUT` trống: cả hai file `.cmd` báo lỗi rõ, exit 1, không tạo file.
- Thiếu FFmpeg: báo lỗi rõ, exit 1. Video giả bị hỏng: báo lỗi, exit 1, không tạo RUN.
- Chụp 2 lần: RUN_001 và RUN_002, ảnh RUN_001 giữ nguyên (so sha1).

**Lỗi/giới hạn**
- Xem thử hiện có 3 khung hình x 3 bộ lọc hoạt hình, chưa phải 3–4 thiết kế khác nhau; thư mục đoạn còn tên `giay-0000-0010`.
- Ghép tự động theo thứ tự: nhạc riêng, ảnh (`IMAGES`) trước, video (`VIDEO`) sau. Muốn khác thì ghi trong `kich-ban.txt`.
- Trước lệnh khóa phạm vi, phiên B đã xem danh sách tiến trình và tên file nhật ký phiên ngoài dự án (không mở nội dung).

**Quyết định đã được duyệt:** chưa có duyệt nào cho xóa file có sẵn, commit, push, hay đặt skill vào `.claude/`.

**Task tiếp theo:** chờ Orchestrator nghiệm thu BASE; chờ người dùng duyệt skill.

## 2026-12-28 20:50 — Execution A (chốt BASE)

**Task:** khung thư mục, `.gitignore`, README, lịch sử, bảng đề xuất. Dừng theo lệnh siết quyền (Orchestrator chuyển lại).

**File được phép tạo/sửa**
- Trước lệnh siết quyền: khung thư mục và `.gitkeep`, `.gitignore`, `.gitattributes`, `README.md`, file lịch sử này.
- Sau lệnh: chỉ tạo mới `CLAUDE.md` và nối cuối file lịch sử.

**Thay đổi thực tế**
- Tạo: 7 file `.gitkeep` trong cây `01_` đến `04_`; `LICH_SU_DU_AN.md`.
- Sửa: `.gitignore` (bản cuối 20:47), `README.md` (bản cuối 20:48, ghi trọn vẹn, không dở dang).
- Không sửa `.gitattributes`, không sửa mã. Không di chuyển, xoá, commit, push. `CLAUDE.md` chưa tạo.

**Kết quả kiểm tra** (đều chạy trước lệnh siết quyền)
- `git check-ignore -q --no-index`: 49/49 đường dẫn mẫu đúng (20:47). Ảnh, video, nhạc bị chặn ở mọi nơi; ngoại lệ: `.mp4`/`.mov` mọi cấp trong `04_OUTPUT/` và `.mp4` trong `output/` cũ.
- `python -m unittest discover -s tests` (Python của `.venv`, trong `he-thong/`): 4/4 OK, exit 0 (20:48, sau bản ghi của Execution B).
- NOT_VERIFIED: Execution A chưa chạy hai file `.cmd` từ đầu đến cuối; README chưa được ai khác rà.

**Khai báo:** trước khi có chính sách SOURCE, Execution A đã chạy `ffprobe` trên `input/zz-mau-thu.mp4` và xem 1 khung hình trong `preview/capture` tạo từ file đó.

**Quyết định đã được duyệt** (Orchestrator chuyển lại, Execution A chưa nhận trực tiếp từ người dùng)
- Source do người dùng toàn quyền.
- Video hoàn thiện được duyệt trong `04_OUTPUT` được git theo dõi và push; commit/push vẫn chờ lệnh.

**Chờ người dùng quyết**
- Tạo `CLAUDE.md`.
- Xoá mục cũ/trùng: `input/`, `kich-ban/`, `preview/`, `output/`, `docs/`, `he-thong/.tam/`.
- Commit (gồm 26 mục xoá đã stage và các file mới).

**BACKLOG**
- Preview Engine, Capture thật, Template, thiết kế ảnh, xử lý nguồn, render cuối.
- Nối `2-LAM-VIDEO.cmd` với phần xem trước và mẫu mới (hiện chưa nối).
- Ảnh xem thử bị xoá khi chạy lại `1-XEM-THU`: đọc code lúc 20:47 thấy đã bỏ lệnh xoá; Execution A chưa chạy thử để xác nhận.
- GitHub từ chối file lớn hơn 100 MB: khi làm render phải tính tới.
- Ảnh mẫu `.jpg` trong `01_TEMPLATE` đang bị chặn: muốn đưa lên thì phải là ảnh không riêng tư và thêm ngoại lệ.
- Sau khi dọn thư mục cũ: bỏ luật cũ trong `.gitignore`, bỏ câu về thư mục cũ trong README.

**Trạng thái dừng:** Execution A dừng sau khi gửi báo cáo, không nhận thêm việc.

## 2026-12-28 20:50 — Execution B (bản ghi cuối)

**Task:** Dừng theo lệnh siết quyền (Orchestrator chuyển lại): chỉ báo trạng thái, không sửa mã, không chạy chương trình, không đọc nội dung file.

**Trạng thái file của B** (chi tiết thay đổi ở bản ghi 20:48)
- Sửa: `he-thong/tap_van_nghe/{__main__,capture,config,media,script}.py`, `he-thong/tests/test_render.py`, `he-thong/pyproject.toml`, `uv.lock`, `1-XEM-THU.cmd`, `2-LAM-VIDEO.cmd`.
- Tạo: 3 mẫu sao chép trong `03_PREVIEW/01_TEMPLATE/`, `02_KICH_BAN/kich-ban.txt`, `he-thong/skill-nhap/video-production/SKILL.md`, `he-thong/xem_truoc/` (kèm `mau-nhap/`).
- Chương trình cũ: đã kiểm bằng dữ liệu giả trước lệnh dừng. CHƯA KIỂM: video thật, mẫu anime dùng AI, dựng video cuối.
- `he-thong/xem_truoc/`: dở dang, CHƯA KIỂM, chưa chạy lần nào.

**Kết quả `git check-ignore`** (đường dẫn giả định)
- Bị chặn: `01_INPUT/{VIDEO,IMAGES,AUDIO}`, `input/`, hai thư mục capture, `03_PREVIEW/01_TEMPLATE/*.jpg`, `04_OUTPUT/*.tmp`, `he-thong/{.tam,models,.venv}`, `.env`, `.claude/settings.local.json`.
- Không chặn: `04_OUTPUT/*.mp4`, `output/*.mp4`, `02_KICH_BAN/kich-ban.txt`, `01_TEMPLATE/*.toml`, `.claude/skills/**`.
- Index còn 26 mục xóa đã stage, không phải của B; commit lúc này sẽ kèm chúng.

**Đề xuất kiểm soát agent** (chưa cài)
- `.claude/settings.json` của dự án: cấm đọc/sửa `01_INPUT/**`, `input/**`; hỏi trước khi chạy ffmpeg, ffprobe, `*.cmd`, `git add/commit/push`.
- Hook PreToolUse chặn lệnh nhắc tới thư mục nguồn khi người dùng chưa tự tạo file cho phép.
- Hook pre-commit chặn file media ngoài `04_OUTPUT/`.
- Giới hạn: luật theo công cụ hoặc chuỗi lệnh không chặn được script mở file gián tiếp hay đường dẫn ghép từ biến; agent có quyền ghi có thể đề nghị sửa chính các luật; pre-commit bỏ qua được bằng `--no-verify` và không đi theo khi clone. Chắc hơn: chỉ đưa nguồn vào dự án khi đã đồng ý xử lý, hoặc chạy agent bằng tài khoản không có quyền đọc thư mục nguồn.

**Skill:** chỉ ở dạng nháp, chưa cài; đã rút câu xin duyệt cài.

**Chờ người dùng quyết định:** có làm tiếp phần xem trước 3–4 thiết kế hay không; có cài skill và cơ chế kiểm soát hay không; xử lý 26 mục xóa đã stage trước khi commit.

**Trạng thái:** DỪNG.

## 2026-12-28 20:51 — Execution B

**Task:** Đặt skill `video-production` vào dự án.

**File tạo/sửa:** tạo `.claude/skills/video-production/SKILL.md` (chép từ `he-thong/skill-nhap/`, bản nháp còn giữ); sửa một dòng trong bản nháp về việc git chặn ảnh trong `01_TEMPLATE`.

**Kiểm thử:** `cmp` hai bản giống nhau.

**Quyết định đã được duyệt:** người dùng trực tiếp đồng ý đặt skill vào `.claude/skills/video-production/` trong phiên B. Không bao gồm cơ chế kiểm soát agent, commit hay push.

**Task tiếp theo:** không có; chờ người dùng.

## 2026-12-28 20:51 — Bàn giao cuối của Execution A (Orchestrator chuyển, Execution B ghi)

- Cấu trúc trước (lúc A mở phiên, theo ảnh chụp git status): tap_van_nghe/, tests/, input/, output/, config.toml ở gốc; 26 mục xoá đã stage. Lúc 20:43: he-thong/, input/, kich-ban/, preview/, output/, docs/ (đổi trong khoảng giữa; không phải A; ai đổi: chưa xác định).
- Cấu trúc sau: thêm 01_INPUT/{VIDEO,IMAGES,AUDIO}, 02_KICH_BAN, 03_PREVIEW/{01_TEMPLATE,02_CAPTURE}, 04_OUTPUT; thư mục cũ còn nguyên.
- Trùng chức năng: input, kich-ban, preview/template, preview/capture, output trùng với cây 01_-04_; hai bản xem trước song song (tap_van_nghe/capture.py và xem_truoc/).
- A tạo: 7 .gitkeep, LICH_SU_DU_AN.md. A sửa: .gitignore, README.md.
- CLAUDE.md: chưa tạo; người dùng chưa trả lời trong phiên A.
- File thử/tạm/cache, người hoặc phiên tạo đều CHƯA XÁC ĐỊNH: input/zz-mau-thu.mp4; preview/capture (18 ảnh); he-thong/.tam/.../silent.mp4; he-thong/{tap_van_nghe,tests}/__pycache__; he-thong/.venv và he-thong/models (môi trường và model).
- Source: không xử lý, trừ ngoại lệ đã khai (ffprobe input/zz-mau-thu.mp4 và xem 1 khung hình, trước khi có chính sách). Unittest dùng nguồn giả do ffmpeg sinh.
- Ngoài D:/tap-van-nghe: có, hạn chế: ListAgents; command -v uv/ffmpeg/ffprobe; đọc 2 giá trị git config; unittest tạo file tạm trong thư mục Temp hệ thống (chưa kiểm đã dọn hết). Không mở/đọc file dự án khác.
- Chờ duyệt: tạo CLAUDE.md; xoá mục cũ/trùng; commit; sau khi dọn thì sửa README và .gitignore.
- Ghi chú của Orchestrator: phần A thấy được nối sau bản ghi của A là các bản ghi của Execution B.

## 2026-12-28 20:52 — Execution A

**Task:** tạo `CLAUDE.md`.

**Quyết định đã được duyệt:** người dùng đồng ý trực tiếp trong phiên Execution A: tạo `CLAUDE.md`; chưa xoá gì.

**File tạo/sửa:** tạo `CLAUDE.md` ở gốc; nối cuối file lịch sử này. Không xoá, di chuyển, commit, push.

**Kiểm tra:** chỉ xem metadata. Không chạy test.

**Chờ người dùng quyết:** xoá các mục cũ/trùng (đã hoãn); commit.

## 2026-12-28 20:56 — Execution A (hoàn tất BASE)

**Task:** phần A của lệnh "FORCE BASE COMPLETION".

**Quyết định đã được duyệt** (người dùng gửi trực tiếp trong phiên A): hoàn thành BASE; tạo `CLAUDE.md`, file lịch sử, Skill `video-production` trong `.claude/skills/`; dọn thư mục trùng/thừa đã xác minh. Không commit, push. Không tự suy diễn quyền xoá media nguồn, dữ liệu người dùng hay file chưa xác minh.

**Đã xoá** (16 file, 10 thư mục; xoá từng đường dẫn)
- `docs/`: rỗng.
- `output/` (`.gitkeep`): thay bằng `04_OUTPUT/`; file này có trong HEAD nên khôi phục được.
- `preview/template/` (3 file `.toml`): trùng từng byte với `03_PREVIEW/01_TEMPLATE/`.
- `kich-ban/`: nội dung có hiệu lực trùng `02_KICH_BAN/`, chỉ khác một dòng chú thích.
- `he-thong/skill-nhap/`: bản nháp trùng từng byte với bản đã cài.
- `he-thong/tap_van_nghe/__pycache__/`, `he-thong/tests/__pycache__/`: cache tự sinh (9 file).
- `he-thong/.tam/` (`silent.mp4`, 786480 B): file tạm lúc dựng còn sót, xoá mà không mở.
- Trừ `output/.gitkeep`, các file trên không khôi phục được từ git.

**Giữ lại**
- `input/` (`zz-mau-thu.mp4`, 954795 B): media, nguồn gốc chưa xác định.
- `preview/capture/` (18 ảnh, 1778651 B): sinh từ video trên, phiên tạo chưa xác định.
- `he-thong/xem_truoc/` và `mau-nhap/`: phần xem trước mới dở dang, chờ người dùng quyết.
- `he-thong/.venv/`, `he-thong/models/`: cần để chạy.

**File tạo/sửa**
- `CLAUDE.md`: bổ sung khoá workspace, cấm truy cập chéo, deploy, điểm dừng, giới hạn của file chỉ thị.
- `.claude/skills/video-production/SKILL.md`: thêm một dòng buộc tuân theo `CLAUDE.md`. Bản cài do phiên khác tạo trước đó.
- `.gitignore`: bỏ luật chặn `04_OUTPUT/` và `output/`, mở khoá `04_OUTPUT/`; chặn file tạm bằng luật chung.
- `README.md`: cập nhật thư mục cũ, liên kết tới quy tắc và lịch sử.

**Kiểm tra**
- `git check-ignore -q --no-index`: 33/33 đường dẫn mẫu đúng (20:55).
- Không còn `__pycache__`, `.tam`, `*.tmp`, `*.pyc` ngoài `.venv/`.
- NOT_VERIFIED: chưa chạy unittest sau khi dọn, vì test tự sinh media giả mà lệnh này cấm.

**Ngoại lệ**
- Còn hai chỗ trùng chức năng: `input/` với `01_INPUT/`, `preview/capture/` với `03_PREVIEW/02_CAPTURE/`. Có hai bản xem trước song song (`tap_van_nghe` và `xem_truoc`).
- Trong đợt này Execution A không mở hay xử lý media nào. Ngoại lệ cũ đã khai (`ffprobe` và xem 1 khung hình) vẫn giữ nguyên.

**Trạng thái:** bàn giao cho Reviewer B. B nối báo cáo riêng. Execution A dừng sau khi bàn giao.

## 2026-12-28 20:58 — Execution A (sửa theo review của B)

**Task:** sửa ba điểm Reviewer B nêu (Orchestrator chuyển lại).

**File sửa**
- `.claude/skills/video-production/SKILL.md`: tạo `he-thong/.tam/` trước khi ghi vào đó; lệnh test dùng Python của `.venv` như `CLAUDE.md`, đặt `TMPDIR`/`TEMP`/`TMP` trong dự án.
- `.gitignore`: chặn thêm `*.avif`, `*.dng`; `04_OUTPUT/` vẫn mở khoá.
- Không sửa `CLAUDE.md`.

**Kiểm tra:** `git check-ignore` 7 đường dẫn mẫu (kết quả in trong phiên A). Không chạy test, không xử lý media; lệnh mới trong Skill chưa được chạy thử (NOT_VERIFIED).

**Chờ người dùng xác nhận trực tiếp:** xoá `input/` và `preview/` (Orchestrator báo người dùng đã chọn xoá). `he-thong/xem_truoc/` giữ lại cho giai đoạn sau.

## 2026-12-28 21:01 — Execution A (xoá hai thư mục cũ)

**Quyết định đã được duyệt** (người dùng xác nhận trực tiếp trong phiên A): xoá `input/` (gồm `zz-mau-thu.mp4`, người dùng xác nhận không phải video của họ) và `preview/`, không mở file, chấp nhận không khôi phục được; giữ `he-thong/xem_truoc/`; cho sửa `.gitignore`, `README.md`, nối file này.

**Đã xoá**
- `input/`: `zz-mau-thu.mp4` (954795 B), `.gitkeep`.
- `preview/`: 18 ảnh xem thử (1778651 B), `.gitkeep`.

**File sửa:** `.gitignore` (bỏ luật của hai thư mục cũ), `README.md` (bỏ câu nhắc hai thư mục cũ).

**Kiểm tra:** `git check-ignore` 21/21 đường dẫn mẫu đúng. Không chạy test, không mở hay xử lý media.

**Ngoại lệ còn lại / BACKLOG**
- `he-thong/xem_truoc/` và `mau-nhap/`: giữ cho giai đoạn sau, dở dang, chưa kiểm thử, song song với bản xem trước đang dùng.
- `CLAUDE.md` và Skill còn nhắc "input/ cũ": không sửa vì ngoài phạm vi được duyệt lần này; không ảnh hưởng gì.
- Chưa commit: toàn bộ cây mới còn untracked.

**Trạng thái:** Execution A dừng.

## 2026-12-28 21:01 — Reviewer (phiên Execution B): review BASE

**Phạm vi:** tên file, metadata, `git status`, `git check-ignore`; đọc `CLAUDE.md`, `SKILL.md`, `.gitignore`, file lịch sử (người dùng cho phép trực tiếp trong phiên B). Không chạy test hay chương trình, không đụng media, không sửa file nào ngoài bản ghi này. Bàn giao của A đã có trong các bản ghi 20:56, 20:58, 21:01 nên không chép lại.

| # | Tiêu chí | Kết quả | Bằng chứng và ghi chú |
|---|---|---|---|
| 1 | `CLAUDE.md` đủ quyền đọc/ghi, phạm vi, bảo vệ source | PASS | Có mặc định từ chối, khóa workspace, luật riêng cho nguồn và `04_OUTPUT`. |
| 2 | Không còn thư mục trùng chưa xử lý | PASS | Không còn `input/`, `preview/`, `output/`, `kich-ban/`, `docs/`. Ngoại lệ người dùng đã duyệt: `he-thong/xem_truoc/`. |
| 3 | Skill đã cài, nội dung phù hợp | PASS (KHÔNG ĐỘC LẬP) | Phiên B viết Skill; A sửa theo ba điểm B nêu, đã đọc lại. Lệnh mới NOT_VERIFIED. |
| 4 | Lịch sử có báo cáo A và B | PASS | Đủ bản ghi của cả hai. Không chứng minh được bản ghi cũ chưa bị sửa vì file chưa được git theo dõi. |
| 5 | File tạm/test xử lý đúng phạm vi, có danh sách | PASS | Danh sách ở bản ghi 20:56 và 21:01; không còn `.tam`, `__pycache__`. Duyệt xóa: dựa trên bản ghi của A, reviewer không chứng kiến. |
| 6 | `.gitignore` chặn source/preview/capture, giữ `04_OUTPUT` | PASS | `check-ignore`: nguồn và ảnh capture bị chặn; media trong `04_OUTPUT` theo dõi được; tạm, log, bí mật bị chặn. |
| 7 | Không ngoài phạm vi, không xử lý source, không commit/push | PASS, có ngoại lệ đã khai (một phần KHÔNG ĐỘC LẬP) | HEAD vẫn `4d9a210`, 26 mục xóa stage như cũ, không có commit mới. Ngoại lệ bên dưới. |

**Ngoại lệ đã khai (đều do phiên liên quan tự khai)**
- A: `ffprobe` và xem 1 khung hình của `input/zz-mau-thu.mp4` trước khi có chính sách; `ListAgents`, đọc 2 giá trị git config; test tạo file trong Temp hệ thống (chưa kiểm đã dọn hết).
- B: xem danh sách tiến trình và tên file nhật ký phiên ngoài dự án trước lệnh khóa phạm vi; `uv` tải thư viện `pillow`.

**Không độc lập:** phần đường dẫn và `RUN_xxx` trong `he-thong/tap_van_nghe`, hai file `.cmd`, 3 mẫu và kịch bản sao chép, `he-thong/xem_truoc/`, Skill. Cần người khác rà nếu muốn đánh giá khách quan.

**NOT_VERIFIED:** unittest và hai file `.cmd` sau khi dọn; lệnh trong Skill sau khi A sửa; video thật, mẫu anime dùng AI, dựng video cuối; nội dung `README.md`, `.gitattributes`, `kich-ban.txt`, mã nguồn (không đọc trong đợt review này); `he-thong/xem_truoc/` chưa chạy lần nào.

**Góp ý nhỏ, không chặn BASE**
- Lệnh test trong `CLAUDE.md` chưa đặt `TMP` trong dự án như Skill, nên vẫn ghi file tạm ra ngoài.
- Lệnh test cần `.venv` đã có; máy mới phải tạo môi trường trước (suy luận, chưa thử).
- `CLAUDE.md` và Skill còn nhắc `input/ cũ` đã xóa.
- Chưa commit: cây mới còn untracked; commit sẽ kèm 26 mục xóa đã stage.

**Kết luận:** 7/7 PASS ở mức BASE, kèm các giới hạn trên. **Trạng thái:** DỪNG.

## 2026-12-28 21:05 — Execution A (chuẩn bị commit và push BASE)

**Quyết định đã được duyệt** (người dùng trả lời trực tiếp "có" trong phiên A): đọc 30 file sắp commit để kiểm tra; stage, commit "chore: establish video recreation base", push nhánh làm việc lên kho công khai; thêm một commit nhỏ chỉ ghi mã commit vào file này. Commit và push chỉ sau khi Reviewer B đạt phần đã stage. Không force, không amend, không rebase.

**Danh sách dự kiến:** 30 file thêm/sửa và 26 mục xoá khung cũ đã stage từ trước. Loại `he-thong/xem_truoc/` (9 file, giữ trên máy).

**Kiểm trước khi stage**
- `git fetch`: nhánh làm việc trên GitHub không có commit mới.
- Đọc và quét nội dung: không thấy khoá, token, email, số điện thoại, đường dẫn cá nhân hay file media. `uv.lock` chỉ được quét theo mẫu, trỏ tới pypi.org và files.pythonhosted.org.
- Không chạy test, không xử lý media.

**Lưu ý**
- `pyproject.toml` và `uv.lock` vẫn có `pillow` (Execution B ghi là thêm cho phần dở dang đang loại ra).
- Skill và lịch sử còn trỏ tới `he-thong/xem_truoc/`, thư mục này không có trên kho.
- Đính chính BACKLOG: `config.py` đã giới hạn video 90 MB (`max_size_mb`), dưới mức 100 MB của GitHub.

## 2026-12-28 21:08 — Execution A (đã commit và push BASE)

- Commit `d6bbb5d46db3e41c26de7e0a5996fd2e5a536d7a`: "chore: establish video recreation base". Cây `0aa629f98c518ddcefbf119a6fca9951b9eaddd0`, đúng cây Reviewer B đạt (Orchestrator chuyển lại).
- Push thường lên nhánh làm việc của `origin`, không force; sau push, GitHub trùng HEAD.
- 29 file thêm, 1 sửa, 26 mục xoá; 87684 byte thêm hoặc sửa.
- Ngoài git: `he-thong/xem_truoc/` (9 file).
- Không chạy test, không xử lý media.

**Trạng thái:** sau commit ghi mã này, Execution A dừng.
