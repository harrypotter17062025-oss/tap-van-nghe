# LỊCH SỬ DỰ ÁN

> **Bản đã tinh gọn.** Bản đầy đủ nằm ở commit `205a62d` (đã push).
> Xem: `git show 205a62d:LICH_SU_DU_AN.md`
> Khôi phục, ghi đè file này: `git restore --source=205a62d -- LICH_SU_DU_AN.md`

Quy định ghi: bản ghi mới nối vào cuối file. Không sửa, không xoá bản ghi cũ; chỉ tinh gọn khi người dùng yêu cầu và bản gốc còn trong git. Kho công khai: không ghi email, tên người hay thông tin riêng.

Mỗi bản ghi gồm: ngày giờ, phiên, task, file tạo/sửa/di chuyển, kết quả, kiểm thử và bằng chứng, lỗi/giới hạn, quyết định đã được duyệt, task tiếp theo.

## Trạng thái hiện tại (lúc tinh gọn)

- BASE đã xong, đã commit và push lên nhánh làm việc (`d6bbb5d`, rồi `205a62d`). `main` trên GitHub chưa đổi.
- Cây: `01_INPUT/{VIDEO,IMAGES,AUDIO}`, `02_KICH_BAN/`, `03_PREVIEW/{01_TEMPLATE,02_CAPTURE}`, `04_OUTPUT/`, `.claude/skills/video-production/`, `he-thong/`.
- `he-thong/xem_truoc/` (9 file) dở dang, chỉ có trên máy.
- Chưa dựng video thành phẩm.

## Mốc thời gian (2026-12-28)

**A** là Execution A (cấu trúc, tài liệu). **B** là Execution B (Preview, sau đó Reviewer). **Chuyển lại** nghĩa là Orchestrator chuyển lời, phiên thực hiện chưa nghe trực tiếp từ người dùng.

### 1. Khởi điểm (trước 20:46)

- **Quyết định:** chưa có.
- **Thay đổi (không do A):** lúc A mở phiên, ở gốc có `tap_van_nghe/`, `tests/`, `input/`, `output/`, `config.toml`; đến 20:43 đã thành `he-thong/`, `input/`, `kich-ban/`, `preview/`, `output/`, `docs/`. Phiên đổi: chưa xác định.
- **Kết quả:** 26 mục khung cũ bị xoá đã stage (`analysis/`, `assets/`, `config/`, `generated/`, `input/`, `output/`, `preview/`, `scripts/`, `config.json`, `vr.cmd`); `README.md` đã sửa và nhiều file mới, chưa commit. Phiên tạo: chưa xác định.
- **Trạng thái:** phần còn dùng đã vào `d6bbb5d`.
- **Bằng chứng:** HEAD `4d9a210`, `git status`.

### 2. Khung thư mục (A, 20:46)

- **Quyết định (chuyển lại):** khoá phạm vi trong `D:/tap-van-nghe`; `CLAUDE.md` chờ người dùng đồng ý trực tiếp. Chưa duyệt xoá, di chuyển, commit, push.
- **Thay đổi:** cây `01_` đến `04_` với 7 file `.gitkeep`; thêm luật `.gitignore`; tạo file lịch sử.
- **Kết quả:** `check-ignore` 30/30; unittest 4/4 OK (lúc B đang sửa code).
- **Trạng thái:** xong.

### 3. Chương trình sang cây mới (B, 20:48)

- **Quyết định (chuyển lại):** thu hẹp phạm vi về BASE.
- **Thay đổi:**
  - `config.py`: đường dẫn sang `01_INPUT`, `02_KICH_BAN`, `03_PREVIEW/…`, `04_OUTPUT`.
  - `capture.py`, `__main__.py`: bỏ lệnh xoá toàn bộ thư mục capture; mỗi lần chụp tạo `RUN_xxx` mới.
  - `media.py`, `script.py`, `test_render.py`: đổi đường dẫn, câu chữ. Hai file `.cmd`: đổi thư mục được mở.
  - Chép 3 mẫu và kịch bản sang cây mới, giữ bản gốc.
  - Viết nháp Skill; tạo `xem_truoc/` (dở dang, 4 mẫu nháp trong `mau-nhap/`); thêm `pillow` vào `pyproject.toml`, `uv.lock` cho phần này.
- **Kết quả** (dữ liệu giả trong `he-thong/.tam/`, đã dọn): unittest 4/4; `uv lock --check` đạt; ffmpeg/ffprobe 9.1; 8 đường dẫn tồn tại, nạp được 3 mẫu. `01_INPUT` trống: hai file `.cmd` báo lỗi rõ, exit 1, không tạo file. Thiếu FFmpeg: báo lỗi rõ, exit 1. Video giả bị hỏng: báo lỗi, exit 1, không tạo RUN. Chụp 2 lần, `RUN_001` giữ nguyên (so sha1).
- Ghép tự động theo thứ tự: nhạc riêng, ảnh trước, video sau; muốn khác thì ghi trong `kich-ban.txt`.
- **Trạng thái:** xong, trừ `xem_truoc/`.

### 4. Chính sách nguồn, thành phẩm và siết quyền (A, B, 20:47–20:51)

- **Quyết định (chuyển lại):** nguồn do người dùng toàn quyền; video hoàn thiện đã duyệt trong `04_OUTPUT` được git theo dõi và push, commit/push vẫn chờ lệnh; mặc định từ chối đọc, sửa, chạy.
- **Thay đổi (A):** `.gitignore` chặn media ở mọi nơi trừ thành phẩm; viết lại `README.md`.
- **Kết quả:** `check-ignore` 49/49; unittest 4/4 (20:48).
- **Trạng thái:** luật `04_OUTPUT` đổi tiếp ở mốc 6.

### 5. Skill và `CLAUDE.md` (20:51–20:52)

- **Quyết định (người dùng trực tiếp):** đặt Skill vào dự án (phiên B; không gồm cơ chế kiểm soát agent, commit, push); tạo `CLAUDE.md`, chưa xoá gì (phiên A).
- **Thay đổi:** `.claude/skills/video-production/SKILL.md` (B), `CLAUDE.md` (A).
- **Kết quả:** `cmp` Skill đã cài với bản nháp giống nhau.
- **Trạng thái:** xong.

### 6. Hoàn tất BASE (A, 20:56–20:58)

- **Quyết định (người dùng trực tiếp, lệnh "FORCE BASE COMPLETION"):** hoàn thành BASE, `CLAUDE.md`, lịch sử, Skill; dọn thư mục trùng/thừa đã xác minh; không commit, push; không suy diễn quyền xoá media nguồn, dữ liệu người dùng hay file chưa xác minh.
- **Thay đổi:**
  - Xoá đợt 1 (xem "Đã xoá").
  - `CLAUDE.md`: thêm khoá workspace, cấm truy cập chéo và deploy, điểm dừng, giới hạn của file chỉ thị. Skill: buộc theo `CLAUDE.md`.
  - `.gitignore`: bỏ luật chặn `04_OUTPUT/`, `output/`; mở khoá `04_OUTPUT/`; file tạm chặn bằng luật chung.
  - Sửa theo review của B: Skill tạo `he-thong/.tam/` trước khi ghi; lệnh test dùng Python của `.venv`, đặt `TMPDIR`/`TEMP`/`TMP` trong dự án; chặn thêm `*.avif`, `*.dng`.
- **Kết quả:** `check-ignore` 33/33, sau sửa 7/7; không còn `__pycache__`, `.tam`, `*.tmp`, `*.pyc` ngoài `.venv/`.
- **Trạng thái:** xong.

### 7. Xoá hai thư mục cũ và review (21:01)

- **Quyết định (người dùng trực tiếp, phiên A):** xoá `input/` (xác nhận `zz-mau-thu.mp4` không phải video của họ) và `preview/`, không mở file, chấp nhận không khôi phục được; giữ `he-thong/xem_truoc/`.
- **Thay đổi:** xoá đợt 2; bỏ luật và câu cũ trong `.gitignore`, `README.md`.
- **Kết quả:** `check-ignore` 21/21. Review của B: **7/7 PASS ở mức BASE** (xem dưới).
- **Trạng thái:** xong.

### 8. Commit và push (21:05–21:08)

- **Quyết định (người dùng trực tiếp trả lời "có", phiên A):** đọc 30 file để kiểm, stage, commit, push nhánh làm việc, thêm một commit ghi mã; chỉ sau khi B đạt phần đã stage; không force, amend, rebase.
- **Thay đổi:** `d6bbb5d46db3e41c26de7e0a5996fd2e5a536d7a` "chore: establish video recreation base" (29 thêm, 1 sửa, 26 xoá; 87684 byte thêm/sửa). `205a62d` ghi mã commit. Không đưa `xem_truoc/` lên.
- **Kết quả:** `git fetch` không có commit mới. Không thấy khoá, token, email, số điện thoại, đường dẫn cá nhân, media (`uv.lock` chỉ quét theo mẫu: pypi.org, files.pythonhosted.org). B đạt đúng cây `0aa629f98c518ddcefbf119a6fca9951b9eaddd0` (chuyển lại). Push thường; GitHub trùng HEAD.
- **Trạng thái:** xong.

## Review của B (21:01)

Phạm vi: tên file, metadata, `git status`, `check-ignore`; đọc `CLAUDE.md`, Skill, `.gitignore`, lịch sử (người dùng cho phép trực tiếp). Không chạy test, không đụng media.

| Tiêu chí | Kết quả | Ghi chú |
|---|---|---|
| `CLAUDE.md` đủ quyền, phạm vi, bảo vệ nguồn | PASS | |
| Không còn thư mục trùng chưa xử lý | PASS | Ngoại lệ người dùng đã duyệt: `xem_truoc/` |
| Skill đã cài, nội dung phù hợp | PASS, không độc lập | B viết, A sửa; lệnh mới NOT_VERIFIED |
| Lịch sử có báo cáo A và B | PASS | Không chứng minh được bản ghi cũ chưa bị sửa (lúc đó chưa được git theo dõi) |
| File tạm/test xử lý đúng, có danh sách | PASS | Việc duyệt xoá dựa trên bản ghi của A |
| `.gitignore` chặn nguồn/capture, giữ `04_OUTPUT` | PASS | |
| Không ngoài phạm vi, không xử lý nguồn, không commit/push | PASS, có ngoại lệ đã khai | Một phần không độc lập |

**Không độc lập, cần người khác rà:** phần đường dẫn và `RUN_xxx`, hai file `.cmd`, 3 mẫu và kịch bản chép, `xem_truoc/`, Skill.

## Đã xoá

**Đợt 1** (20:56; 16 file, 10 thư mục, xoá từng đường dẫn):

| Mục | Lý do | Khôi phục |
|---|---|---|
| `docs/` | rỗng | không cần |
| `output/.gitkeep` | thay bằng `04_OUTPUT/` | được, có trong `4d9a210` |
| `preview/template/` (3 `.toml`) | trùng từng byte với `03_PREVIEW/01_TEMPLATE/` | không từ git; bản trùng còn |
| `kich-ban/` | trùng nội dung hiệu lực, khác một dòng chú thích | không từ git; bản mới còn |
| `he-thong/skill-nhap/` | trùng từng byte với bản cài | không từ git; bản cài còn |
| hai `__pycache__/` (9 file) | cache | tự sinh lại |
| `he-thong/.tam/` (`silent.mp4`, 786480 B) | file tạm lúc dựng, xoá không mở | không |

**Đợt 2** (21:01), không khôi phục được:

- `input/`: `zz-mau-thu.mp4` (954795 B), `.gitkeep`.
- `preview/`: 18 ảnh xem thử (1778651 B), `.gitkeep`.

26 mục khung cũ xoá trong `d6bbb5d` khôi phục được từ `4d9a210`.

Phiên tạo ra `zz-mau-thu.mp4`, ảnh capture, `silent.mp4`, `__pycache__`, `.venv`, `models`: chưa xác định.

## Ngoại lệ đã khai

- **A, nguồn:** trước khi có chính sách, chạy `ffprobe` trên `input/zz-mau-thu.mp4` và xem 1 khung hình trong `preview/capture` tạo từ nó.
- **A, ngoài `D:/tap-van-nghe`:** `ListAgents`; `command -v uv/ffmpeg/ffprobe`; đọc 2 giá trị git config; test tạo file trong Temp hệ thống (chưa kiểm đã dọn hết).
- **B:** trước lệnh khoá phạm vi, xem danh sách tiến trình và tên file nhật ký phiên ngoài dự án (không mở nội dung); `uv` tải thư viện `pillow`.
- Unittest dùng nguồn giả do ffmpeg sinh, không dùng file của người dùng.

## NOT_VERIFIED

- Unittest và hai file `.cmd` chưa chạy lại sau khi dọn.
- Lệnh test mới đặt file tạm trong dự án chưa được chạy thử.
- Video thật, mẫu anime dùng AI, dựng video cuối.
- `xem_truoc/` chưa chạy lần nào.
- Review của B không đọc `README.md`, `.gitattributes`, `kich-ban.txt`, mã nguồn (A đọc và quét trước khi push, không phải review độc lập).
- Lệnh test cần có sẵn `.venv`; máy mới phải tạo trước (B suy luận, chưa thử).

## Chưa giải quyết

- Có làm tiếp `xem_truoc/` (xem trước 3–4 thiết kế) hay không.
- `pyproject.toml`, `uv.lock` còn `pillow` của phần chưa đưa lên; Skill và lịch sử còn trỏ tới `xem_truoc/` không có trên kho.
- Cơ chế kiểm soát agent (B đề xuất, chưa cài): `.claude/settings.json` cấm đọc/sửa nguồn, hỏi trước khi chạy ffmpeg, ffprobe, `*.cmd`, `git add/commit/push`; hook chặn lệnh nhắc tới thư mục nguồn; hook pre-commit chặn media ngoài `04_OUTPUT/`. Giới hạn: không chặn được truy cập gián tiếp; agent có quyền ghi có thể đề nghị sửa luật; pre-commit bỏ qua được bằng `--no-verify` và không đi theo khi clone. Chắc hơn: chỉ đưa nguồn vào khi đã đồng ý xử lý, hoặc chạy agent bằng tài khoản không đọc được nguồn.

## Backlog

- Preview Engine, Capture thật, Template, thiết kế ảnh, xử lý nguồn, render cuối.
- 3–4 phương án thiết kế khác nhau cho mỗi đoạn. Hiện có 3 khung hình × 3 bộ lọc hoạt hình; thư mục đoạn còn tên `giay-0000-0010`.
- Nối `2-LAM-VIDEO.cmd` với phần xem trước và mẫu mới.
- GitHub từ chối file trên 100 MB; `config.py` đã giới hạn video 90 MB (`max_size_mb`).
- Ảnh trong `01_TEMPLATE` đang bị chặn; muốn đưa lên phải là ảnh không riêng tư và thêm ngoại lệ.

## 2026-12-28 21:14 — Tinh gọn lịch sử (Execution A)

- **Quyết định (người dùng trực tiếp, phiên A):** "đồng ý rút gọn lịch sử và sửa CLAUDE.md, chưa commit". Yêu cầu do Orchestrator chuyển lại.
- **Thay đổi:** viết lại file này từ bản ở `205a62d` (3366 từ, 24259 byte). `CLAUDE.md`: lệnh test giữ file tạm trong dự án, bỏ "input/ cũ", thêm quy định tinh gọn lịch sử. Skill: bỏ "input/ cũ".
- **Kết quả:** không chạy test, không đụng media.
- **Trạng thái:** chưa stage, chưa commit; chờ B review.
- **Bằng chứng:** `git diff 205a62d`.

## 2026-12-28 21:15 — Commit bản tinh gọn (Execution A)

- **Quyết định (người dùng trực tiếp, phiên A):** "B kiểm đạt thì commit và push".
- **Thay đổi:** stage `CLAUDE.md`, Skill, file này.
- **Trạng thái:** chờ B đạt đúng cây đã stage rồi mới commit, push.

## 2026-12-28 21:16 — Reviewer B: bản tinh gọn

**PASS** so với `205a62d`: còn đủ quyết định, SHA, review, ngoại lệ, xoá/khôi phục, NOT_VERIFIED, việc mở. Diff 3 file; nguồn bị chặn, ảnh/video `04_OUTPUT` không bị chặn. Không chạy test.

Ghi chú: (1) Đính chính: kiểm trước commit, B đã đọc `README.md`, `.gitattributes`, `kich-ban.txt`, mã nguồn (`uv.lock` chỉ quét); sau push: PASS. (2) Mất dòng quy định mỗi bản ghi gồm gì. (3) Lúc kiểm chưa file nào stage, khác bản ghi 21:15. (4) Không độc lập với phần B viết.

## 2026-12-28 21:17 — Đã commit và push bản tinh gọn (Execution A)

- **Commit:** `0a537608b934514fc6324d330f9dd947a09ff6e7` "docs: condense project history and align test command", đã push lên nhánh làm việc, không force; GitHub trùng HEAD.
- **Kết quả:** B PASS cây `0c81a10da44cc4ef5b8dc50a3c523c7de4a5158c`; phần thêm sau đó chỉ là 6 dòng review của B.
- **Việc mở (B ghi):** bản gọn mất dòng quy định mỗi bản ghi gồm những gì.
- **Trạng thái:** bản ghi này chưa commit, sẽ đi cùng commit sau.

## 2026-12-28 21:25 — Kiểm toán và sửa lỗi sau BASE (Execution A)

- **Task:** kiểm toán chỉ đọc toàn repo và lịch sử commit, sau đó sửa P1 và các P2 được duyệt. B kiểm toán độc lập (Orchestrator chuyển lại: 8/8 PASS, không P0/P1, 10 mục P2).
- **Kiểm toán:** không P0; không thấy secrets trong 5 commit; không file lớn hay artifact; không file track nào khớp ignore; hash 2 model khớp mã. A xếp 1 mục P1: video chưa duyệt được ghi thẳng vào `04_OUTPUT`.
- **Sửa:** video dựng vào `03_PREVIEW/02_CAPTURE/BAN_NHAP/`, duyệt rồi mới chép sang `04_OUTPUT` (`config.py`, `__main__.py`, `2-LAM-VIDEO.cmd`, `README.md`, `SKILL.md`, dòng "Cách chạy" trong `CLAUDE.md`); `render.py` thay file bằng `os.replace`, lưu tên `-moi` nếu bản cũ đang mở; gỡ `pillow` (`pyproject.toml`, `uv.lock`); `.gitignore` chặn thêm `he-thong/xem_truoc/`, một số đuôi media, file nén, `credentials.json`, `id_rsa*`, `*.pfx`; sửa docstring file test; khôi phục dòng quy định nội dung bản ghi.
- **Kiểm thử:** `uv lock` và `uv lock --check` đạt, chỉ gỡ `pillow`; unittest 4/4 OK, file tạm trong `he-thong/.tam` (đã xoá thư mục rỗng sau khi chạy); `git diff --check` exit 0; `check-ignore` đúng cho các mẫu thử.
- **NOT_VERIFIED:** chạy thật `1-XEM-THU.cmd` / `2-LAM-VIDEO.cmd` (test không đi qua `__main__.py`); nhánh ghi đè và nhánh file đang mở trong `render.py`.
- **Backlog:** video vượt dung lượng bị bỏ; SAR (B ghi, cần video thật); trùng tên file ở thư mục con; phân biệt hoa/thường của luật chặn.
- **Không sửa:** đường dẫn máy trong commit `4d9a210` và email trong commit (phải viết lại lịch sử); nhánh mặc định `main`, rào kỹ thuật chặn đọc nguồn (chờ người dùng).
- **Người dùng duyệt trực tiếp:** sửa P1 + P2, chạy `uv lock` và unittest sẵn có; commit và push nhánh làm việc chỉ sau khi B PASS; không force push.
- **Task tiếp theo:** B review cây đã stage. Merge `main` mới được Orchestrator chuyển lại, chờ người dùng xác nhận trực tiếp.

## 2026-12-28 21:28 — Reviewer B: bản sửa sau kiểm toán (Orchestrator chuyển lại)

Reviewer B: PASS cây `0449712f35f85f3ac01bd69f9b4bc0b85f5af2d1`. Rà tĩnh, không chạy; `uv lock` và unittest theo A. Còn lại (P2): nếu `van-nghe-moi.mp4` cũng đang mở thì mất video vừa dựng; `CLAUDE.md` mục "Đường dẫn chuẩn" chưa nhắc `BAN_NHAP`.

## 2026-12-28 21:28 — Đã commit, push và đưa lên `main` (Execution A)

- **Task:** đưa bản sửa đã review lên nhánh làm việc và `main`.
- **Kết quả:** commit nguồn `3700da1488b4cbfb914672ebde3b3da58062a606`; `main` fast-forward từ `7994710` sang đúng SHA đó (SHA sau merge trùng SHA nguồn, không có merge commit); không force.
- **Kiểm thử:** trên mã của cây này, unittest 4/4 OK và `uv lock --check` đạt. Kiểm `origin/main` sau khi đẩy: 30 file, không thấy media, cache, file tạm, file khoá; không thấy mẫu bí mật hay email trong nội dung (không quét `uv.lock`).
- **Lỗi/giới hạn:** các mục NOT_VERIFIED như bản ghi 21:25. Email vẫn nằm trong thông tin commit.
- **Backlog:** hai mục P2 của B ở bản ghi trên.
- **Người dùng duyệt trực tiếp:** commit, push nhánh làm việc sau B PASS; "B PASS thì fast-forward main, không force push".
- **Task tiếp theo:** không, dừng chờ chỉ thị. Bản ghi này đi trong commit chỉ lịch sử ngay sau `3700da1`, cũng được fast-forward lên `main`.
