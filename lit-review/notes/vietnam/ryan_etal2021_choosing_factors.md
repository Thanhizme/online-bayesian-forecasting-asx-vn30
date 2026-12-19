# Ryan, Ruan, Zhang & Zhang (2021) — Choosing Factors for the Vietnamese Stock Market

- **Trích dẫn**: Ryan, N., Ruan, X., Zhang, J. E., & Zhang, J. A. (2021). Choosing Factors for the Vietnamese Stock Market. *Journal of Risk and Financial Management*, 14(3), 96. https://doi.org/10.3390/jrfm14030096 (CC BY)
- **Link**: https://mdpi-res.com/d_attachment/jrfm/jrfm-14-00096/article_deploy/jrfm-14-00096.pdf — file `papers/vietnam/ryan_etal_2021_jrfm_choosing_factors_vn.pdf`
- **Mức đọc**: abstract, data, kết luận; lướt bảng. Peer review: có.

## Câu hỏi
FF3, FF4, FF5 — mô hình nào tốt nhất cho VN; HML có thừa khi có RMW/CMA; chọn proxy profitability nào; khác biệt SOE/non-SOE.

## Dữ liệu
Toàn bộ cổ phiếu HOSE, HNX (gồm UPCoM), tháng, 8/2007–7/2015, Datastream (giá điều chỉnh); lọc |return ngày| ≤ 50%, tháng ≤ 200%; loại tháng có ≥10 ngày không có return (thin trading); 135 mã (12/2007) → 438 (2015), ~89% giá trị giao dịch.

## Phương pháp
Portfolio sort 2×3 kiểu Fama–French, GRS, max squared Sharpe ratio (Fama–French 2018), hồi quy factor-on-factors.

## Kết quả chính
FF5 > FF3/FF4; HML **không thừa** ở VN (khác Mỹ); operating profitability tốt hơn cash/ROE profitability; HML và RMW đóng góp lớn nhất vào max Sh²; GRS không bác bỏ mô hình nào (power thấp do mẫu ngắn). FF3 tốt nhất cho non-SOE, FF5 cho SOE.

## Hạn chế
Mẫu ngắn (8 năm), power thấp; không có anomaly momentum/reversal; không phí giao dịch.

## Liên quan dự án
- Tham khảo cách **làm sạch dữ liệu VN** (lọc return cực trị, thin trading) — áp dụng cho pipeline dữ liệu của dự án.
- Đối chiếu với Huang et al. (2023): EP (không phải BM) là value proxy tốt hơn trong mẫu dài hơn → kết luận factor ở VN nhạy với giai đoạn mẫu (lại một dấu hiệu non-stationarity).
