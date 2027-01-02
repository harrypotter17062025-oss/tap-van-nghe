# Tập văn nghệ

Biến video và ảnh thành video hoạt hình để làm nền cho tiết mục múa.

> **Đã có phim hoàn chỉnh đầu tiên: "Đi để trở về", 5 phút 03 giây, 94 cảnh.** Phim không nằm trong kho vì nặng, được chia sẻ qua Google Drive.

## File nào để ở đâu?

| Bạn cần | Vào thư mục |
|---|---|
| Đưa video nguồn vào | `01_INPUT/VIDEO` |
| Đưa hình ảnh vào | `01_INPUT/IMAGES` |
| Đưa nhạc vào | `01_INPUT/AUDIO` |
| Sửa kịch bản | `02_KICH_BAN/kich-ban.txt` |
| Xem mẫu thiết kế | `03_PREVIEW/01_TEMPLATE` |
| Xem ảnh xem trước | `03_PREVIEW/02_CAPTURE` |
| Xem video vừa dựng (bản nháp) | `03_PREVIEW/02_CAPTURE/BAN_NHAP` |
| Cất video đã ưng ý | `04_OUTPUT` |

Thư mục `he-thong` là phần máy chạy, không cần mở.

Quy tắc cho trợ lý AI nằm ở [CLAUDE.md](CLAUDE.md), lịch sử công việc ở [LICH_SU_DU_AN.md](LICH_SU_DU_AN.md).

## Cách làm

1. Chép video, ảnh, nhạc của bạn vào các thư mục trong `01_INPUT`.
2. Nhấp đúp **1-XEM-THU**. Trong `03_PREVIEW/02_CAPTURE`, mở thư mục `RUN_...` có số lớn nhất để so ảnh của các mẫu (`anime-am`, `anime-trong`, `hoat-hinh-nhanh`).
3. Mở `02_KICH_BAN/kich-ban.txt`, ghi mẫu bạn thích. Muốn chọn thứ tự hoặc cắt đoạn thì làm theo ví dụ trong file.
4. Nhấp đúp **2-LAM-VIDEO**. Video nháp nằm ở `03_PREVIEW/02_CAPTURE/BAN_NHAP/van-nghe.mp4`.
5. Xem bản nháp. Ưng ý thì chép nó sang `04_OUTPUT`.

## Muốn chạy lại

Đổi file trong `01_INPUT` hoặc sửa kịch bản, rồi nhấp đúp lại **1-XEM-THU** hoặc **2-LAM-VIDEO**.

- Mỗi lần chạy **1-XEM-THU** tạo một thư mục `RUN_...` mới, ảnh của lần trước được giữ nguyên.
- Chạy lại **2-LAM-VIDEO** sẽ **ghi đè** bản nháp `van-nghe.mp4`. Muốn giữ bản nháp cũ thì đổi tên nó trước. Video trong `04_OUTPUT` không bị đụng tới.
- Nếu bản nháp cũ đang mở trong trình phát, bản mới được lưu thành `van-nghe-moi.mp4`.

Trong `01_INPUT` có nhạc thì video dùng nhạc đó (có nhiều file thì chỉ lấy một), không có thì giữ tiếng gốc.

## Làm phim hoạt hình "Đi để trở về"

Đây là cách làm khác với hai nút trên: nhân vật chibi và bối cảnh được **vẽ mới hoàn toàn bằng code**, không phải lọc màu từ ảnh hay video.

1. Chép đúng một file beat vào `01_INPUT/AUDIO`. Các mốc cắt cảnh đã đo theo bản beat dài 220,8 giây; dùng bản khác thì chương trình sẽ báo và dừng. Giọng dẫn và ảnh thật để ở `01_INPUT/HOAT_HINH`: `loi-dan.wav` (bốn câu dẫn, nghỉ ở dấu ba chấm) và bốn ảnh `ket-1-ao-dai`, `ket-2-chuyen-di`, `ket-3-lop-hoc`, `ket-4-tap-the`. Thiếu file nào thì phim dùng giọng AI hoặc hình vẽ thay.
2. Chép `he-thong/hoat_hinh/ten_rieng.mau.toml` thành `ten_rieng.toml` rồi ghi tên thật. File này chỉ nằm trên máy.
3. Nhấp đúp **3-LAM-HOAT-HINH**. Phim, bản nhẹ và ảnh kịch bản nằm trong `03_PREVIEW/02_CAPTURE/BAN_NHAP`.

Lần đầu cần mạng để tải thư viện, phông chữ và giọng đọc (khoảng 70MB). Cần có Google Chrome.
Nếu bị ngắt giữa chừng, chạy lại sẽ làm tiếp các cảnh còn thiếu.

Chạy từng phần, trong cửa sổ lệnh ở thư mục dự án:

| Lệnh | Việc |
|---|---|
| `3-LAM-HOAT-HINH canh 60` | Vẽ lại cảnh 60 (và cảnh 61, vì hai cảnh hoà vào nhau) |
| `3-LAM-HOAT-HINH anh 60` | Vẽ lại ảnh đại diện của cảnh 60 |
| `3-LAM-HOAT-HINH am-thanh` | Làm lại âm thanh |
| `3-LAM-HOAT-HINH ghep` | Ghép lại phim sau khi sửa |
| `3-LAM-HOAT-HINH tat-ca --luong 2` | Vẽ 2 cảnh cùng lúc: nhanh hơn, tốn RAM hơn |

### Công nghệ

| Phần | Công nghệ | File |
|---|---|---|
| Nhân vật, đồ vật, bố cục | SVG sinh bằng Python | `net_ve.py`, `canh.py` |
| Vẽ SVG thành ảnh | Google Chrome qua Playwright | `dung_phim.py` |
| Nền kiểu sơn dầu, ghép lớp, hoà cảnh | OpenCV, NumPy (nhiều lớp nét cọ theo hướng màu) | `net_ve.py`, `dung_phim.py` |
| Giọng đọc | sherpa-onnx với giọng Piper `vais1000`; đổi vai bằng WORLD (pyworld) | `am_thanh.py` |
| Tiếng chim, gió, tàu, piano | Tổng hợp bằng NumPy, SciPy | `am_thanh.py` |
| Khớp nhịp | Đo beat 96 nhịp/phút, cắt cảnh theo ô nhịp 2,5 giây | `canh.py`, `am_thanh.py` |
| Mã hoá, ghép phim | FFmpeg (H.264, AAC) | `dung_phim.py` |

Không dùng AI tạo ảnh hay tạo video. Giấy phép: phông Montserrat (OFL), giọng vais1000 (CC BY 4.0, cần ghi nguồn khi công bố).

## File của bạn và kho công khai

Dự án này nằm trên một kho công khai, ai cũng xem được những gì đã đưa lên.

- **File nguồn là của bạn.** Trợ lý AI không tự tìm, tải, mở hay xử lý chúng khi bạn chưa yêu cầu. Chúng không được đưa lên kho, ảnh xem trước cũng vậy.
- **Video nháp và video hoàn thiện** không được đưa lên kho vì nặng. Chúng được chia sẻ qua Google Drive. Chỉ chép vào `04_OUTPUT` bản bạn đã duyệt.
- **Kịch bản** cũng được đưa lên, nên đừng ghi thông tin riêng vào đó.

## Cài lần đầu trên máy mới

Chạy một lần lệnh này, và cần có mạng trong lần chạy đầu tiên:

```
winget install astral-sh.uv Gyan.FFmpeg.Essentials
```

Phong cách AI dùng [AnimeGANv3](https://github.com/TachibanaYoshino/AnimeGANv3), chỉ cho mục đích phi thương mại.
