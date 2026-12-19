# tools

Công cụ một lần cho dữ liệu LSEG (xuất tay từ LSEG Workspace tại UEH). Giấy phép LSEG chưa xác nhận: **chạy trên máy của mình, không gửi file dữ liệu cho công cụ AI**. Các script chỉ in số đếm, tên cột và ngày; không in giá.

| Script | Việc |
|---|---|
| `lseg_inspect.py` | Xem cấu trúc các file `.xlsx` trong `data/raw/LSEG/` |
| `lseg_clean.py` | Ghi CSV gọn vào `data/raw/LSEG/clean/` (cũ trước mới sau, tên cột viết thường); tách phần 2024+ của VN30, VN-Index, E1VFVN30 sang `clean/sealed/`; kiểm tra chất lượng (chỉ số đếm) |
| `lseg_compare.py` | So VN30 LSEG với dữ liệu ghép miễn phí, chỉ trên dữ liệu đến 29/12/2023 |

```
python tools/lseg_inspect.py
python tools/lseg_clean.py      # đóng Excel trước (Excel khóa file đang mở)
python tools/lseg_compare.py
```
