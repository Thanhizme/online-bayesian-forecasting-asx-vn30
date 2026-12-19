# Nhật ký AU-C

## Dữ liệu (trước khi có kế hoạch khóa)

- **2026-11-30:** danh sách mã: DatAnalysis Advanced Search, All Companies, Market Cap History = 20150630 → `data/raw/asx20/mcap_20150630.csv` (2.131 dòng). Quy tắc chọn và 20 mã: PLAN.md §2. Lần chạy đầu bị lỗi đọc số có dấu phẩy nên in ra thứ tự chữ cái; đã sửa, không quyết định gì từ lần lỗi.
- **2026-12-01:** cổ tức 20 mã: DatAnalysis Advanced Search, Dividend History, Ex Date > 20120701 → `data/raw/asx20/dividends.csv` (608 dòng, 13/08/2012 – 24/11/2026; 31 dòng bằng USD: BHP, RIO, CSL, WDS, AMC, BXB).
- **2026-12-01:** giá ngày DatAnalysis không xuất được toàn bộ (Download CSV / Spreadsheet chỉ xuất trang đang hiện, tối đa 100 dòng; không có lựa chọn "All" khi kết quả lớn). Các file thử `CBA_unadjusted.csv`, `CBA_adjusted.csv`, `data/raw/pricehistory-dailyadj.xls` chỉ 50–100 dòng, không dùng.
- **2026-12-01, giai đoạn holdout bị nhìn thấy:** ảnh chụp màn hình trang Price History của CBA (giá ngày 09–11/2026) đã được gửi cho trợ lý AI. Holdout AU-C chưa có mô hình nào chạy; thị trường chung 2024–2026 đã biết từ holdout AU-A. Ghi lại để minh bạch.
- **2026-12-01:** Yahoo (yfinance, `auto_adjust=False`, `actions=True`) cho 19 mã còn giao dịch → `data/raw/asx20/yahoo/<MÃ>.csv`, từ 2012-06-01. Mỗi mã 3.674 dòng (gồm cả dòng ngày nghỉ và dòng chưa xong của ngày tải; cần lọc như `australia/data.py`). Yahoo ghi "split" cho WES (2), SUN (2), MQG (1), AMC (1): có thể là tách tách công ty con (Coles 2018), hợp nhất cổ phiếu, chuyển Amcor Ltd → Amcor plc; phải kiểm tra từng trường hợp. WFD không có trên Yahoo. Nguồn chính dự kiến: LSEG (UEH); Yahoo để đối chiếu.
