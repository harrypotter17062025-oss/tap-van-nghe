---
name: video-production
description: Quy trình sản xuất video tiết mục trong dự án này (phân tích nguồn, chia đoạn 10 giây, ảnh xem trước, mẫu, kiểm tra chất lượng, dựng video sau khi duyệt). Dùng khi người dùng yêu cầu làm việc với video, ảnh xem trước, mẫu hoặc video thành phẩm của dự án.
---

# Sản xuất video trong dự án

## Điều kiện bắt buộc

- **Tuân theo `CLAUDE.md` ở gốc dự án.** Skill này chỉ mô tả quy trình và lệnh, không tự cấp quyền: mở file, chạy lệnh hay test nào cũng phải được người dùng cho phép.
- **Nguồn:** chỉ xử lý khi người dùng tự đưa file và yêu cầu rõ trong phiên. File có sẵn trong `01_INPUT/` chưa phải là được phép: không mở, không trích khung hình, không phân tích, không chạy xem thử hay dựng.
- Không tìm hay tải video, ảnh ở Downloads, Internet hay nơi khác.
- **Dựng video:** chỉ sau khi người dùng đã xem ảnh xem trước và duyệt.
- **Bản nháp và thành phẩm:** video dựng ra nằm ở `03_PREVIEW/02_CAPTURE/BAN_NHAP/`. Thư mục này và `04_OUTPUT/` đều bị git bỏ qua, chia sẻ qua Google Drive. `04_OUTPUT/` chỉ nhận bản người dùng đã duyệt. Không ghi file thử hay file tạm vào đó. Quyền chia sẻ sản phẩm không cho phép đụng tới nguồn.
- File thử chỉ dùng dữ liệu giả, đặt trong `he-thong/.tam/`; dùng xong chỉ xóa file mình đã tạo.
- Không dùng dịch vụ hay API trả phí. Không gỡ hoặc cài lại FFmpeg khi chưa được phép.
- Repo công khai: không commit hay push khi chưa được yêu cầu.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| `01_INPUT/{VIDEO,IMAGES,AUDIO}` | Nguồn của người dùng, chỉ đọc |
| `02_KICH_BAN/kich-ban.txt` | Chọn mẫu, thứ tự, đoạn cắt |
| `03_PREVIEW/01_TEMPLATE/*.toml` | Mẫu phong cách |
| `03_PREVIEW/02_CAPTURE/RUN_xxx/` | Ảnh xem trước, mỗi lần chạy một RUN mới |
| `03_PREVIEW/02_CAPTURE/BAN_NHAP/` | Video dựng thử, chờ duyệt |
| `04_OUTPUT/` | Video đã duyệt |

## Kiểm tra máy

```bash
ffmpeg -version
ffprobe -version
mkdir -p he-thong/.tam
cd he-thong && TMPDIR="$(pwd -W)/.tam" TEMP="$(pwd -W)/.tam" TMP="$(pwd -W)/.tam" ./.venv/Scripts/python.exe -m unittest discover -s tests -v
```

Chạy bằng Git Bash. Test tự sinh media giả; ba biến `TMPDIR`, `TEMP`, `TMP` giữ file tạm trong `he-thong/.tam/`, không ghi ra ngoài dự án. Thư mục này phải có sẵn, nếu không Python tự chuyển sang thư mục tạm của hệ điều hành.

## Các bước (sau khi được phép)

1. **Phân tích nguồn:** `ffprobe -v error -show_format -show_streams "<video>"`
2. **Trích một khung hình:** `mkdir -p he-thong/.tam && ffmpeg -ss 5 -i "<video>" -frames:v 1 "he-thong/.tam/khung.jpg"` (ffmpeg không tự tạo thư mục cha)
3. **Ảnh xem trước:** `.\1-XEM-THU.cmd` (thêm `--mau <tên>` để chạy một mẫu). Chia đoạn 10 giây, mỗi đoạn 3 khung hình cho từng mẫu, ghi vào `RUN_xxx` mới. Đường dẫn: `RUN_xxx/<mẫu>/<NN-tên>/giay-0000-0010/anh-1.jpg`.
4. **Quản lý mẫu:** mỗi mẫu là một file `.toml` trong `01_TEMPLATE` với `style` (`hayao`, `shinkai`, `nhanh`), `fps`, `image_seconds`, `fade_seconds`. Không để file `.toml` kiểu khác ở đó. Không để ảnh cắt từ nguồn của người dùng ở đó (git chặn `.jpg`, `.png`, `.webp`, nhưng thư mục này dành cho mẫu).
5. **Kiểm tra ảnh:** mở xem từng ảnh: đủ số lượng, không đen, không hỏng, đủ nhân vật. Hiện kiểm tra bằng mắt.
6. **Chờ người dùng duyệt**, rồi ghi mẫu đã chọn vào `kich-ban.txt`.
7. **Dựng bản nháp:** `.\2-LAM-VIDEO.cmd --ten <tên-mới>` (vào `BAN_NHAP/`, trùng tên sẽ ghi đè bản nháp cũ).
8. **Kiểm tra bản nháp:** `ffprobe` để đối chiếu thời lượng và âm thanh, rồi xem lại toàn bộ video.
9. **Chờ người dùng duyệt**, rồi mới chép bản nháp sang `04_OUTPUT/`. Không ghi đè bản đã duyệt nếu chưa được phép.

## Phim hoạt hình vẽ bằng code (`he-thong/hoat_hinh/`)

- Chạy bằng `.\3-LAM-HOAT-HINH.cmd` (`tat-ca`, `anh`, `canh`, `am-thanh`, `ghep`, `kich-ban`); vẫn phải được phép trước khi chạy.
- Thêm hoặc sửa cảnh trong `canh.py`: một hàm nền `b_*()`, một hàm hình `f_*(t, u)`, rồi khai báo trong `_timeline()`. Giữ mốc cắt theo ô nhịp 2,5 giây; `test_hoat_hinh.py` kiểm điều này.
- Xem ảnh (`anh <số>`) trước, đúng rồi mới dựng cảnh (`canh <số>`) và `ghep`.
- Tên người, tên phòng chỉ ghi trong `ten_rieng.toml` (git bỏ qua), không ghi vào mã nguồn. Không vẽ trẻ em trong ảnh, không vẽ logo hay linh vật của công ty.

## BACKLOG (chưa dùng được, không hứa với người dùng)

- 3–4 phương án **thiết kế** khác nhau cho mỗi đoạn. Ba mẫu hiện có chỉ là bộ lọc phong cách hoạt hình. Mã dở dang, chưa kiểm thử ở `he-thong/xem_truoc/`: chỉ có trên máy này (git bỏ qua), cần `pillow` là thư viện dự án không còn khai báo.
- Thư mục đoạn tên `000-010s`, trang so sánh, chạy lại riêng đoạn lỗi, đo thời gian, dùng lại khung hình đã đọc.
- Tự động kiểm tra chất lượng ảnh và video.
- Dựng video theo thiết kế mới.
- Video vượt `max_size_mb` bị bỏ cả công dựng; cần video thật để chỉnh.
- Video có điểm ảnh không vuông (SAR): chưa kiểm, cần video thật.
- Hai file trùng tên ở hai thư mục con: kịch bản chỉ nhận một file, không báo.
- Luật chặn media phân biệt chữ hoa/thường trên máy không phải Windows.
