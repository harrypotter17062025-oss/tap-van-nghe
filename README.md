# Tập văn nghệ

Biến video và ảnh thành video hoạt hình để làm nền cho tiết mục múa.

> **Đang ở giai đoạn dựng khung (BASE), chưa có video thành phẩm.**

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

## File của bạn và kho công khai

Dự án này nằm trên một kho công khai, ai cũng xem được những gì đã đưa lên.

- **File nguồn là của bạn.** Trợ lý AI không tự tìm, tải, mở hay xử lý chúng khi bạn chưa yêu cầu. Chúng không được đưa lên kho, ảnh xem trước và video nháp cũng vậy.
- **Video hoàn thiện:** file trong `04_OUTPUT` không bị chặn, nên có thể được đưa lên kho. Chỉ chép vào đó bản bạn đã duyệt, và chỉ đưa lên khi bạn ra lệnh.
- **Kịch bản** cũng được đưa lên, nên đừng ghi thông tin riêng vào đó.

## Cài lần đầu trên máy mới

Chạy một lần lệnh này, và cần có mạng trong lần chạy đầu tiên:

```
winget install astral-sh.uv Gyan.FFmpeg.Essentials
```

Phong cách AI dùng [AnimeGANv3](https://github.com/TachibanaYoshino/AnimeGANv3), chỉ cho mục đích phi thương mại.
