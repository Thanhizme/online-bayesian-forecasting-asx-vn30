# Dữ liệu tham chiếu chính thức (nhỏ, nhập tay)

## stw_distributions_ssga.csv

Lịch sử chia cổ tức của STW, chép tay từ trang của nhà phát hành (State Street SPDR), mục *Distributions → Distribution History*:
https://www.ssga.com/au/en_gb/intermediary/etfs/state-street-spdr-spasx-200-etf-stw

- Cột: `ex_date` (ngày giao dịch không hưởng quyền), `amount` (A$ mỗi đơn vị, "Dollars Per Unit Distribution").
- Chép ngày 2026-11-19 từ ảnh chụp màn hình trang SSGA.
- **Đã đủ liên tục 06/2014 – 09/2026** (46 kỳ; khai báo trong `australia/data.py`, biến `SSGA_DIV_COVERAGE`). Trang SSGA không có dữ liệu trước 06/2014, nên 2 kỳ năm 2013 (chỉ nằm trong warm-up) vẫn lấy từ Yahoo. Hai kỳ này đã đối chiếu với *Dividend History* trên DatAnalysis (ex-date 24/06/2013: 77,31 cent; 23/12/2013: 124,92 cent) và khớp.
- Lỗi của Yahoo tìm được khi đối chiếu: ex-date 09/2016 trễ 1 ngày; ex-date 03/2020 sớm 10 ngày (20/03 thay vì 30/03); số tiền 09/2018 lệch 0,5%; kỳ 09/2024 bị ghi trùng.
- Trong các khoảng đã có, bảng này **thay hoàn toàn** cột cổ tức của Yahoo. Ngoài các khoảng đó, vẫn dùng Yahoo.

Khi có kỳ mới (sau 09/2026): thêm dòng vào CSV, mở rộng `SSGA_DIV_COVERAGE`, chạy lại và ghi vào `trials.md` của phương pháp.
