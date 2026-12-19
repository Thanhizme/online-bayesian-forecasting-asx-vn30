# Gunay, Bakry & Al-Mohamad (2021) — The Australian Stock Market's Reaction to the First Wave of the COVID-19 Pandemic and Black Summer Bushfires: A Sectoral Analysis

- **Trích dẫn:** Gunay, S., Bakry, W., & Al-Mohamad, S. (2021). The Australian Stock Market's Reaction to the First Wave of the COVID-19 Pandemic and Black Summer Bushfires: A Sectoral Analysis. *Journal of Risk and Financial Management*, 14(4), 175. https://doi.org/10.3390/jrfm14040175 (Open Access, MDPI).
- **Link:** https://www.mdpi.com/1911-8074/14/4/175 (PDF bị chặn 403 khi tải tự động; đọc bản HTML qua trình duyệt).
- **Mức đọc:** Abstract, phương pháp (3), dữ liệu (4), kết luận. Không đọc chi tiết từng bảng.

## Câu hỏi
COVID-19 (đợt 1) và cháy rừng Black Summer tác động thế nào tới 11 ngành của thị trường Úc: tương quan với thị trường Trung Quốc, gãy cấu trúc về volatility, tác động trong khung regime-switching?

## Dữ liệu & giai đoạn
- Giá đóng cửa ngày của **tất cả công ty trong S&P/ASX 200** và Shanghai Composite, Refinitiv Eikon; **01/01/2015–05/06/2020**, 1.416 quan sát/chuỗi.
- Tự dựng 11 chỉ số ngành GICS, cả **cap-weighted** và **equal-weighted**.
- ⚠️ Dùng thành phần ASX 200 (dường như tại thời điểm nghiên cứu) → có thể có survivorship bias; bài không bàn.

## Phương pháp
- **DCC-FIGARCH** (tương quan động ngành Úc – Shanghai, volatility nhớ dài).
- **M-ICSS** (Sansó et al. 2004) kiểm định gãy cấu trúc phương sai.
- **Markov regime-switching regression** (Kim et al. 2008), xác suất chuyển trạng thái phụ thuộc biến ngoại sinh (probit), biến giả COVID.

## Kết quả chính
- Tương quan động cao giữa Shanghai và hầu hết ngành Úc; trong đại dịch, **tài chính, y tế, CNTT, tiện ích giảm đồng biến** với Trung Quốc; các ngành khác đạt mức cao kỷ lục; công ty nhỏ ở consumer staples, energy, materials tăng tương quan với Trung Quốc.
- Gãy cấu trúc volatility ở đa số ngành quanh **18–21/02/2020**; không gãy: consumer staples, industrials, IT, real estate.
- MRSR: tác động có ý nghĩa ở consumer staples (+0,03), industrials (+0,13; giải thích bằng gói hỗ trợ hàng không AUD 715 triệu), real estate (−0,08).

## Hạn chế
- Mẫu kết thúc 06/2020, phân tích sự kiện đơn lẻ; nhiều mô hình nhưng không đánh giá dự báo out-of-sample; khả năng survivorship; hệ số MRSR khó diễn giải kinh tế.

## Liên quan tới dự án
- Bằng chứng trực tiếp ở Úc rằng: (1) **gãy volatility đồng loạt** trong khủng hoảng (phù hợp mô hình changepoint/regime online); (2) **liên kết với Trung Quốc thay đổi theo thời gian và theo ngành** → covariate Shanghai/CSI (hoặc proxy quặng sắt) nên có hệ số thay đổi theo thời gian.
- Cho thấy các bài "regime" ở Úc chủ yếu là phân tích sự kiện in-sample — **khoảng trống**: lọc regime online + đánh giá giao dịch có chi phí.
