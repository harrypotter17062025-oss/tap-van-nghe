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

## 2026-12-28 22:07 — Thử nghiệm 10 công nghệ: điểm khôi phục sau khi máy treo (Execution A)

- **Task:** khảo sát máy và dựng công cụ render cho tối đa 10 video thử nghiệm 5 giây, nội dung tổng hợp bằng code.
- **Quyết định (người dùng trực tiếp ở phiên Orchestrator, chuyển lại):** thay ý tưởng intro bằng 10 hoạt hình "mèo đuổi chuột"; cho xoá video demo cũ đã rõ nguồn gốc sau khi kiểm kê; chỉ video đạt QA mới vào `BAN_NHAP`; không ghi `04_OUTPUT`; video 06 chờ kiểm giấy phép.
- **File:** mã, thư viện, cache và frame nằm trong `he-thong/.tam/demo10/` (git bỏ qua). A làm 10, 01, 08, 09, 07; B làm 03, 04, 05, 02.
- **Đã xoá (A, 21:49, đối chiếu SHA-256 ngay trước khi xoá):** `BAN_NHAP/10_gsap.mp4` (1361757 B), `BAN_NHAP/08_animejs.mp4` (2330789 B), `he-thong/.tam/proto/render/10_gsap_v1_loi.mp4` (1364009 B). Phiên prototype nhận là nơi tạo (Orchestrator chuyển lại). Không khôi phục được; danh sách và mã băm ở `demo10/kiem-ke-video-cu.tsv`.
- **`he-thong/.tam/proto`:** do phiên prototype tự xoá, không phải A (Orchestrator chuyển lại).
- **Kết quả:** Chrome 159 headless, WebGL2 (SwiftShader và GTX 1050) và libx264 chạy được với mẫu 30 frame. Chưa có video mèo đuổi chuột nào hoàn thành.
- **Lỗi/giới hạn:** máy treo và khởi động lại lúc 22:02 (Orchestrator chuyển lại; nhật ký chỉ có Kernel-Power 41). Nguyên nhân chưa rõ. Sau đó thêm ngưỡng dừng khi RAM trống dưới 15%, ưu tiên thấp, giới hạn 8 luồng encode và dọn khoá mồ côi.
- **Task tiếp theo:** render và QA `10_gsap_cat_mouse.mp4`, rồi các video còn lại.

## 2026-12-28 22:10 — Phiên prototype: khảo sát 10 công nghệ, 2 video đã QA rồi bị thay (Execution P)

- **Task:** khảo sát máy và 10 repo (HyperFrames, OpenMotion, Huashu Art Motion, Huashu Motion, ManimGL, Agentic Animation, React Three Fiber, Anime.js, Motion, GSAP), rồi làm 10 video 5 giây, 1920×1080, 30 fps, H.264, không tiếng, nội dung tổng hợp bằng code.
- **Quyết định (người dùng trực tiếp, phiên này):** duyệt cài và render "miễn là chỉ ở trong thư mục root", gồm cả thử cô lập 02 và 06. Sau đó "dừng hẳn, để phiên kia làm mèo đuổi chuột, xóa file cũ". Rồi "xóa luôn khóa registry PythonCore rỗng". Cuối cùng "ghi lịch sử vào LICH_SU_DU_AN.md và tiếp tục làm đủ 10 video".
- **Khảo sát (chỉ đọc):** HEAD `8c5c1eb`, sạch. Xeon E5-2676 v3 12 nhân/24 luồng; RAM 15.9 GB (trống 2.4 GB lúc đo); GTX 1050 2 GB; C: trống 12.1 GB, D: trống 352.8 GB. Python 3.14.5 (hệ thống), 3.12.13 (`.venv`); uv 0.11.14; Node 26.15.0; npm 11.21.3; FFmpeg/FFprobe 9.1; Chrome 159, Edge 159. Đánh giá: 7–10 phải chụp từ trình duyệt; 1, 3, 4, 5 tự ra MP4; 2 (cần Postgres, Redis, S3, cloud MCP) và 6 (AGPL-3.0-only, chỉ hỗ trợ POSIX, pre-release) không nên tích hợp.
- **File tạo:** `he-thong/.tam/proto/` (242 MB: thư viện npm cục bộ, cache, script, ảnh QA; cache, TEMP, HOME, APPDATA và profile Chrome đều chuyển hướng vào đây). Thư mục `03_PREVIEW/02_CAPTURE/BAN_NHAP/`.
- **Kết quả:** `10_gsap.mp4` (1361757 B, sha256 `bb7d75dc…`, render 30.6 s) và `08_animejs.mp4` (2330789 B, sha256 `27179c44…`, render 29.9 s). Chụp từng khung bằng puppeteer-core 26.3.0 + Chrome 159, mã hoá ffmpeg libx264.
- **Kiểm thử:** cả hai video có ffprobe h264 High, yuv420p, 1920×1080, 30/1, 5.000000 s, 150 khung đếm thực tế, 0 luồng âm thanh. Giải mã toàn bộ 0 lỗi. Xem trực tiếp khung đầu, giữa, cuối. ffplay chạy hết, exit 0. Lỗi hình đã sửa trước khi chép vào `BAN_NHAP`: GSAP có viên sáng ở góc khung 0; anime.js có tiêu đề xuống dòng và dấu tiếng Việt bị tách.
- **Sự cố ngoài root (đã hoàn tác):** gọi `python` trần làm chạy Python install manager của Windows. Nó cài Python 3.15.3 vào LOCALAPPDATA đã chuyển hướng (trong `proto/`), đồng thời tạo `HKCU\Software\Python\PythonCore\3.15` và mục Uninstall `pymanager-pythoncore-3.15-64`. Đã gỡ bằng `pymanager uninstall --yes --by-id pythoncore-3.15-64`; kiểm lại: hai mục đã mất, thư mục Python thật không đổi. Gói MSIX của pymanager không bị cập nhật (thư mục gói tạo ngày 2026-05-07). Khoá `PythonCore` rỗng: kiểm lúc 22:0x thì không còn, không cần xoá.
- **Đã xoá:** 3 video do A xoá trước (bản ghi 22:07); P kiểm thấy không còn. `he-thong/.tam/proto/` do P xoá lúc 21:51, sau lệnh "dừng hẳn … xóa file cũ" của người dùng.
- **Ngoại lệ đã khai:** web-fetch README/manifest của 10 repo; `nvidia-smi`; truy vấn registry, Appx, tiến trình (chỉ đọc); ghi 2 ghi chú vào bộ nhớ Claude của dự án (ngoài repo, không có thông tin riêng).
- **Lỗi/giới hạn:** "phát thử" chỉ là ffplay chạy hết không lỗi, chưa có người xem. Chưa thử 01–07 và 09.
- **Trạng thái:** không commit. Không sửa file nào git theo dõi, ngoài bản ghi này.
- **Task tiếp theo:** người dùng bảo "tiếp tục làm đủ 10 video". Bộ mèo đuổi chuột của A và B cũng là 10 công nghệ này, làm trong `demo10/`, và máy vừa treo lúc 22:02. Cần người dùng chọn: P làm phần nào, hay để A và B làm.

## 2026-12-28 22:29 — Bộ mèo đuổi chuột: 10, 01, 03 đã nghiệm thu; 06 BLOCKED (Execution A)

- **Task:** 10 video hoạt hình "mèo đuổi chuột" 5 giây, mỗi công nghệ một video. Theo phân công của Orchestrator, A và B tiếp tục làm.
- **Đã nghiệm thu, đã chép vào `03_PREVIEW/02_CAPTURE/BAN_NHAP/` (không ghi đè, SHA-256 sau khi chép khớp):**
  - `10_gsap_cat_mouse.mp4`, 2672611 B, `975b9a6c617bb62f2a02cefedd592d6e2657f240956667a90d909a1a3f6467ff`. A render, B review PASS.
  - `01_hyperframes_cat_mouse.mp4`, 4216519 B, `229f47c507a662865022e50433a54e2fbdbf69e75a5cda0648c38726b41fa34b`. A render, B review PASS.
  - `03_huashu_art_motion_cat_mouse.mp4`, 20689321 B, `2e101da5c9149c58cec6fd3ad88b3adf545b2f9c94b65a22600d9f4c2ea35db2`. B render, A review PASS (bản trước bị trả lại vì chuột đè mặt mèo).
- **Kiểm thử:** cả ba h264, yuv420p, 1920×1080, 30 fps, 150 frame, 5.000000 s, giải mã không lỗi; có xem frame liên tiếp. Chưa có ghi nhận người dùng tự xem.
- **06 Agentic Animation: BLOCKED vì giấy phép.** AGPL-3.0-only và phụ thuộc Remotion; người dùng chưa xác nhận điều kiện Remotion hay chấp nhận AGPL. Không cài, không đưa mã vào dự án.
- **Chưa xác minh:** bản sao repo `huashu-art-motion` không có file LICENSE ở thư mục gốc; cần tra trước khi phân phối mã.
- **Trạng thái:** không commit, không ghi `04_OUTPUT`. File git theo dõi duy nhất thay đổi là file này.
- **Task tiếp theo:** A làm 08, 09, 07; B làm 04, 05, 02.

## 2026-12-28 22:50 — Bộ mèo đuổi chuột: thêm 08, 04, 09 đã nghiệm thu (Execution A)

- **Đã chép vào `03_PREVIEW/02_CAPTURE/BAN_NHAP/` (không ghi đè, SHA-256 sau khi chép khớp):**
  - `08_animejs_cat_mouse.mp4`, 3834908 B, `b7fe78df9ca3dacc51532f6dec82e1973cfa474dcc6007da0ba0b9f13205cc99`. A render, B review PASS.
  - `04_huashu_motion_cat_mouse.mp4`, 6667928 B, `f92a6bcefcc5959d4a32889992978a451ea1801082ba4c4b51cb1fb381e09f7d`. B render, A review PASS (bản trước bị trả lại vì chân bàn đâm xuyên mặt bàn).
  - `09_motion_cat_mouse.mp4`, 3861086 B, `810343044df6c622698f063f1b887aec7c81b910b525d46b0879fce0155f91a5`. A render, B review PASS.
- **Kiểm thử:** cả ba h264, yuv420p, 1920×1080, 30 fps, 150 frame, 5.000000 s, giải mã không lỗi; có xem frame liên tiếp. Chưa có ghi nhận người dùng tự xem.
- **Tổng:** 6/10 đã vào `BAN_NHAP` (10, 01, 03, 08, 04, 09). 06 vẫn BLOCKED vì giấy phép.
- **Giấy phép (Orchestrator chuyển lại):** hai repo huashu là MIT, file LICENSE có trong git. A tự thấy MIT trong git của `huashu-motion`; chưa tự kiểm với `huashu-art-motion`.
- **Trạng thái:** không commit, không ghi `04_OUTPUT`.
- **Task tiếp theo:** A làm 07; B làm 05, 02.

## 2026-12-28 23:00 — 05 nghiệm thu, 07 chờ review, mục 06 thay bằng Two.js (Execution A)

- **05 đã chép vào `03_PREVIEW/02_CAPTURE/BAN_NHAP/` (không ghi đè, SHA-256 sau khi chép khớp):** `05_manim_cat_mouse.mp4`, 6271290 B, `6f303aad26d27d39d097ec1d61a59666b96200a362179ab95408875f728a2ea3`. B render, A review PASS. h264, yuv420p, 1920×1080, 30 fps, 150 frame, 5.000000 s, giải mã không lỗi.
- **Tổng:** 7/10 đã vào `BAN_NHAP` (01, 03, 04, 05, 08, 09, 10).
- **07 React Three Fiber:** đã render, QA máy PASS, đang chờ B review; chưa chép. SHA-256 `774ca8e21eaa0765a6d620d51522b761d1df5451293ad0c0fa0277d61c119832`.
- **Mục 06:** Agentic Animation vẫn BLOCKED vì giấy phép, không cài, không chạy. Orchestrator giao làm video thay thế bằng Two.js (MIT), tên file `06_twojs_cat_mouse.mp4`. Theo Orchestrator, người dùng đã yêu cầu đề xuất công nghệ thay thế nhưng chưa phản hồi riêng về lựa chọn Two.js.
- **Trạng thái:** không commit, không ghi `04_OUTPUT`.
- **Task tiếp theo:** A làm 06 (Two.js), review 02 khi có; B review 07, làm 02.

## 2026-12-28 23:04 — 07 React Three Fiber nghiệm thu (Execution A)

- **Đã chép vào `03_PREVIEW/02_CAPTURE/BAN_NHAP/` (không ghi đè, SHA-256 sau khi chép khớp):** `07_react_three_fiber_cat_mouse.mp4`, 6199219 B, `774ca8e21eaa0765a6d620d51522b761d1df5451293ad0c0fa0277d61c119832`. A render, B review PASS (Orchestrator báo lại).
- **Kiểm thử:** h264, yuv420p, 1920×1080, 30 fps, 150 frame, 5.000000 s, giải mã không lỗi. Chưa có ghi nhận người dùng tự xem.
- **Tổng:** 8/10 đã vào `BAN_NHAP` (01, 03, 04, 05, 07, 08, 09, 10).
- **Trạng thái:** không commit, không ghi `04_OUTPUT`.
- **Task tiếp theo:** A làm 06 (Two.js), review 02 khi có; B làm 02.

## 2026-12-28 23:09 — 06 thay thế bằng Two.js nghiệm thu (Execution A)

- **Đã chép vào `03_PREVIEW/02_CAPTURE/BAN_NHAP/` (không ghi đè, SHA-256 sau khi chép khớp):** `06_twojs_cat_mouse.mp4`, 5991756 B, `c7303cfc7dd0699e770894b17fab7f34d58633f7278821506d32ab9644fe0548`. A render, B review PASS (Orchestrator báo lại).
- **Đây là video thay thế cho mục 06**, công nghệ Two.js 0.8.26 (MIT), không phải Agentic Animation. Agentic Animation vẫn BLOCKED vì giấy phép: không cài, không chạy, không chép mã. Người dùng chưa phản hồi riêng về lựa chọn Two.js.
- **Kiểm thử:** h264, yuv420p, 1920×1080, 30 fps, 150 frame, 5.000000 s, giải mã không lỗi. Chưa có ghi nhận người dùng tự xem.
- **Tổng:** 9/10 đã vào `BAN_NHAP`; còn thiếu 02 OpenMotion.
- **Trạng thái:** không commit, không ghi `04_OUTPUT`. File tạm chưa dọn.
- **Task tiếp theo:** B nộp bản cuối 02, A review.

## 2026-12-28 23:18 — Đủ 10/10 video mèo đuổi chuột, chờ người dùng xem (Execution A)

- **02 đã chép vào `BAN_NHAP` (không ghi đè, SHA-256 khớp):** `02_openmotion_cat_mouse.mp4`, 9260600 B, `20c6772880a35edaf93c057a0c5a96e523df0fe527c54823076499a5257db66e`. B render, A review PASS.
- **Bộ hoàn chỉnh trong `03_PREVIEW/02_CAPTURE/BAN_NHAP/`:** đúng 10 file mp4, không có file khác. 9 file dùng đúng công nghệ trong danh sách: 01 HyperFrames, 02 OpenMotion, 03 Huashu Art Motion, 04 Huashu Motion, 05 ManimGL, 07 React Three Fiber, 08 Anime.js, 09 Motion, 10 GSAP.
- **Mục 06:** Agentic Animation BLOCKED vì giấy phép (AGPL-3.0-only, phụ thuộc Remotion). File `06_twojs_cat_mouse.mp4` là video thay thế bằng Two.js (MIT); người dùng chưa phản hồi riêng về lựa chọn này.
- **Kiểm cuối ngay trong `BAN_NHAP`:** cả 10 file h264, yuv420p, 1920×1080, 30 fps, 150 frame, 5.000000 s, giải mã không lỗi; 10 SHA-256 khác nhau và khớp bản đã duyệt. SHA-256 đầy đủ nằm ở bản ghi nghiệm thu của từng video.
- **Giới hạn đã biết:**
  - A soi bằng ảnh tĩnh và frame liên tiếp, chưa xem phát thật. Chưa có ghi nhận người dùng tự xem.
  - Video không có âm thanh.
  - 02 OpenMotion: theo B, bên trong nó render bằng HyperFrames và điều khiển timeline bằng GSAP. Thân chuột (frame 85) và mèo (107-108) hẹp lại 1-2 frame khi xoay.
  - 06, 07: quỹ đạo và chuyển động do mã của dự án tính; Two.js và React Three Fiber giữ phần dựng cảnh và vẽ. Thời điểm đổi trạng thái ở 06 đặt sẵn theo kịch bản.
- **Dọn trong `he-thong/.tam/demo10/`:** đã xoá `cache`, `tmp`, `home` và 10 bản trùng trong `thanh-pham` (chỉ sau khi SHA-256 khớp với `BAN_NHAP`). Giữ mã cảnh, package-lock, node_modules, venv, repo, log, qa, file kiểm kê. Sau khi dọn đã render thử 1 frame của cảnh 10 thành công, Chrome 159.0.8154.113; chưa render thử lại 9 cảnh kia.
- **Trạng thái:** không commit, không push, không ghi `04_OUTPUT`.
- **Task tiếp theo:** chờ người dùng xem 10 video và quyết định.

## 2026-12-29 02:43 — Người dùng chốt giữ Two.js cho mục 06 (Orchestrator)

- **Quyết định (người dùng trực tiếp):** giữ `06_twojs_cat_mouse.mp4` cho mục 06; commit `LICH_SU_DU_AN.md` và push.
- **Phiên prototype:** báo người dùng đã chọn cho phiên đó dừng, không làm gì thêm.
- **Trạng thái:** 10/10 video vẫn ở `BAN_NHAP` (git bỏ qua), không ghi `04_OUTPUT`. Chỉ commit file này.
- **Task tiếp theo:** chờ người dùng xem video và báo chỗ cần sửa.

## 2026-12-29 02:50 — Đưa 10 video lên Git, fast-forward main, dọn demo10 (Orchestrator)

- **Người dùng duyệt trực tiếp từng việc:** commit và push lịch sử; fast-forward `main` hai lần; dọn file tạm trong `demo10`; commit 10 video trong `BAN_NHAP` và push; ghi bản này, commit, push, fast-forward `main`. Orchestrator tự chạy các lệnh, không giao Execution.
- **Commit:** `4f3a0cc` (lịch sử), `36cf222` (10 video `*_cat_mouse.mp4`, 66,4 MB). Cả hai đã lên `quangna5-dev` và `main`, không force push. Blob của 10 video trên `origin/quangna5-dev` khớp file trên máy.
- **`.gitignore`:** không sửa. `03_PREVIEW/02_CAPTURE` vẫn bị chặn; 10 video được thêm theo tên bằng `git add -f`.
- **Đã xoá trong `he-thong/.tam/demo10/` (khoảng 570 MB):** ảnh thử, ảnh review, bản render cũ, log, cache của cảnh 05. Giữ mã 10 cảnh, thư viện, venv, repo và bảng kiểm kê. SHA-256 của 10 video không đổi sau khi dọn.
- **Giới hạn:** chưa render thử lại sau lần dọn này. Chưa có ghi nhận người dùng đã xem video. `04_OUTPUT` vẫn chỉ có `.gitkeep`.
- **Task tiếp theo:** dừng, chờ chỉ thị. Bản ghi này đi trong commit chỉ lịch sử ngay sau `36cf222`.

## 2026-12-29 02:57 — Tự chép 03_PREVIEW và 04_OUTPUT sang Google Drive sau mỗi commit (Orchestrator)

- **Quyết định (người dùng trực tiếp):** commit thì file tự lên Google Drive, giữ cấu trúc như git, để chia sẻ bằng một link. Người dùng tự đăng nhập Google Drive cho máy tính (bản 135.0.1.0).
- **Đã làm:** thêm hook `.git/hooks/post-commit` và cấu hình `drive.target` = `G:/My Drive/tap-van-nghe`. Cả hai chỉ có trên máy này, không nằm trong kho; clone sang máy khác phải cài lại.
- **Cách chạy:** chỉ chép file đã commit trong `03_PREVIEW` và `04_OUTPUT`, một chiều từ máy sang Drive. Không xoá gì trên Drive; bản mới commit ghi đè file cùng tên. Drive tắt thì commit vẫn thành công, lần sau chép bù. Chạy lại bằng tay: `git hook run post-commit`.
- **Kiểm thử:** chạy hook trực tiếp: 13 file (10 video, 3 mẫu) khớp blob ở HEAD; chạy lần hai chép 0 file; đích không tồn tại thì chỉ báo, không ghi trạng thái.
- **Giới hạn:** chưa xác nhận Drive đã tải xong lên mạng. Chưa có ghi nhận link công khai đã bật; việc này người dùng tự làm. Chưa thử với commit có file mới hay file bị xoá.
- **Task tiếp theo:** dừng, chờ chỉ thị. Bản ghi này đi trong commit chỉ lịch sử ngay sau `8e8c20e`.

## 2026-12-29 02:59 — Git chặn 03_PREVIEW và 04_OUTPUT, chỉ chia sẻ qua Google Drive (Orchestrator)

- **Quyết định (người dùng trực tiếp):** không đưa `03_PREVIEW` và `04_OUTPUT` lên git nữa vì nặng, để qua Google Drive. Thay quy tắc cũ cho phép sản phẩm đã duyệt trong `04_OUTPUT` lên git.
- **Đã sửa:** `.gitignore` chặn hai thư mục, chỉ giữ `.gitkeep` và `01_TEMPLATE/*.toml` (nhẹ, chương trình cần). Gỡ 10 video `*_cat_mouse.mp4` khỏi git; file trên máy và trong ổ Drive còn nguyên. Cập nhật `CLAUDE.md`, `README.md`, `SKILL.md` của video-production và `PrivacyTest` trong `test_render.py`.
- **Hook `post-commit` (chỉ trên máy này), thay cách mô tả ở bản ghi trước:** sau mỗi commit chép từ ổ đĩa mọi file mới hoặc đã đổi trong hai thư mục sang Drive, kể cả video nháp chưa duyệt. Bỏ qua `RUN_*` (ảnh trích từ nguồn), file tạm và `.gitkeep`. Vẫn một chiều, không xoá trên Drive.
- **Kiểm thử:** `git check-ignore` đúng với 10 đường dẫn mẫu; hook chép 13 file và so khớp, chạy lần hai chép 0 file; SHA-256 của 10 video trên máy không đổi. **Chưa chạy bộ test.**
- **Giới hạn:** 10 video (khoảng 66 MB) vẫn nằm trong lịch sử git từ `36cf222`; không viết lại lịch sử.
- **Task tiếp theo:** dừng, chờ chỉ thị. Bản ghi này đi cùng commit thay đổi, ngay sau `831c3a2`.

## 2026-12-31 05:50 — Phim hoạt hình "Đi để trở về" và mã nguồn (phiên Claude trên cloud)

- **Task:** dựng phim nền 5 phút theo kịch bản của người dùng, rồi đưa mã nguồn vào kho.
- **Quyết định (người dùng trực tiếp, phiên này):** cho dùng ảnh, beat và kịch bản đã gửi trong phiên; duyệt phim và yêu cầu sửa cảnh cảm ơn, after credit; cho cập nhật mã, push nhánh làm việc và merge `main`.
- **Phạm vi:** làm trên bản clone trong máy cloud, không phải `D:/tap-van-nghe`. Không đụng file trên máy người dùng.
- **File tạo:** `he-thong/hoat_hinh/` (`cau_hinh.py`, `net_ve.py`, `canh.py`, `dung_phim.py`, `am_thanh.py`, `tai_nguyen.py`, `kich_ban_hinh.py`, `__main__.py`, `ten_rieng.mau.toml`), `he-thong/tests/test_hoat_hinh.py`, `3-LAM-HOAT-HINH.cmd`.
- **File sửa:** `he-thong/pyproject.toml` và `uv.lock` (thêm nhóm `hoat-hinh`, không đổi thư viện cũ), `.gitignore` (chặn `ten_rieng.toml`), `README.md`, `SKILL.md`. Không sửa `CLAUDE.md` và mã `tap_van_nghe/`.
- **Kết quả:** phim 302,6 giây, 9078 khung hình, 1920×1080, 30 fps, 102 cảnh. Phim, ảnh kịch bản, ảnh nguồn và beat không đưa lên kho; đã gửi người dùng trong phiên chat.
- **Riêng tư:** tên người, tên phòng và thơ giải thưởng tách ra `ten_rieng.toml`, chỉ có trên máy. Có test kiểm mã nguồn không chứa các tên này.
- **Kiểm thử (Linux, Python 3.12):** unittest 9/9 OK. Chạy mã trong kho: âm thanh, 102 ảnh, 4 cảnh (19, 20, 101, 102), ghép phim và ảnh kịch bản; phim ghép ra khớp bản đã giao (SSIM thấp nhất 0,988, lấy mẫu mỗi giây một khung hình).
- **NOT_VERIFIED:** chưa chạy trên Windows, kể cả `3-LAM-HOAT-HINH.cmd`. Chưa dựng liền một mạch đủ 102 cảnh bằng bản mã đã đóng gói (98 cảnh còn lại lấy từ bản mã gốc trước khi đóng gói). Âm thanh chỉ kiểm bằng máy, chưa có người nghe xác nhận. Chưa chiếu thử ở hội trường.
- **Giới hạn:** mốc nhạc đo riêng cho một bản beat dài 220,8 giây. Mặc định vẽ một cảnh mỗi lần vì máy người dùng từng treo khi thiếu RAM (bản ghi 2026-12-28 22:07).
- **Task tiếp theo:** người dùng chạy thử trên Windows; xác nhận kết quả bình chọn và sự đồng ý của người được nêu tên trước khi chiếu.

## 2027-01-01: Chỉnh phim nền theo góp ý lần 2

- Người dùng yêu cầu bốn điểm: lời dẫn chậm và trầm hơn, bỏ tiếng tàu ở đoạn đầu; bỏ hai câu thoại ở nhà ga; thay phần sau "Idea by" bằng ảnh thật của phòng và lời chúc năm mới; bảng tên trong đoạn hiến máu chỉ hiện ở cảnh đầu và cảnh cuối.
- Phim còn 94 cảnh, vẫn dài 302,6 giây. Thêm `he-thong/hoat_hinh/anh_that.py`. Bốn ảnh thật nằm trong `01_INPUT/IMAGES` (git bỏ qua); thiếu ảnh thì cảnh đó dùng hình vẽ.
- Tiếng tàu nhỏ ở đoạn nhà ga vẫn giữ. Giọng dẫn là giọng tạm, người dùng sẽ gửi giọng nam thay sau.
- Đã chạy 9 test, đều đạt (Linux). Chưa chạy trên Windows. Chưa commit, chưa push.

## 2027-01-02: Thay giọng nam và bỏ tiếng còi tàu

- Người dùng gửi bản thu giọng nam 15 giây, đọc đủ bốn câu dẫn. Đã thay giọng AI, giữ nguyên tốc độ đọc, nghỉ 1 giây ở dấu ba chấm.
- Tiếng còi tàu nằm trong 16,1 giây đầu của chính file beat (giây 12–28 của phim). Đã bỏ đoạn đó và kéo dài piano mở đầu. Bỏ cả hai tiếng còi nhỏ ở đoạn nhà ga.
- Giọng dẫn và ảnh thật chuyển sang `01_INPUT/HOAT_HINH` (git bỏ qua) để công cụ ghép video không lấy nhầm.
- Hình của phim không đổi. Chưa commit, chưa push.
- Người dùng đồng ý cập nhật code: đưa hai lần chỉnh sửa (2027-01-01 và 2027-01-02) lên `quangna5-dev` rồi gộp vào `main`.
