# Hai paper momentum gần đây ở VN (ghi chung): IMOM (2022) và entropy-momentum (2026)

## 1. Hoang, Tran & Pham (2022) — The idiosyncratic momentum anomaly: a study of Vietnam stock market
- **Trích dẫn**: Hoang, V. H., Tran, T. T. C., & Pham, V. S. (2022). The idiosyncratic momentum anomaly: A study of Vietnam stock market. *The University of Danang – Journal of Science and Technology*, 20(12.1), 103–107.
- **Link**: https://jst-ud.vn/jst-ud/article/download/8112/5755/12939 — file `papers/vietnam/jstud_idio_momentum.pdf`. Mức đọc: toàn bài (5 trang).
- **Dữ liệu**: Datastream, cổ phiếu niêm yết **và đã hủy niêm yết** HOSE+HNX, phi tài chính, 7/2010–6/2021; lọc giá < 5.000đ, BE âm, < 15 ngày giao dịch/tháng.
- **Phương pháp**: IMOM = lợi suất phần dư FF3 (cửa sổ 36 tháng), 12 tháng, chuẩn hóa (Blitz–Hanauer–Vidojevic); sort quintile; Fama–MacBeth; GRS.
- **Kết quả**: H−L **0,79%/tháng** (≈9,48%/năm); EXRET tăng đơn điệu 0,0013→0,0092; GRS bác bỏ CAPM/FF3/FF5 (6,73; 7,70; 6,48); không do crash risk; **phụ thuộc trạng thái thị trường**: IMOM sau thị trường "Up" dự báo mạnh (1%).
- **Hạn chế**: tạp chí trong nước, ngắn; long-short; không phí; mâu thuẫn với Huang et al. (2023) (momentum thô không có ý nghĩa) — có thể vì IMOM khác momentum thô.
- **Liên quan**: bằng chứng **momentum phụ thuộc regime (market state)** ở VN → chính là cơ chế mà mô hình regime online có thể khai thác: bật/tắt tín hiệu theo xác suất posterior của regime "Up".

## 2. Vu, Nguyen & Hoang (2026) — An integrated momentum strategy based on entropy and behavioral overreaction: Evidence from Vietnam
- **Trích dẫn**: Vu, L. T., Nguyen, M. P., & Hoang, Q. A. (2026). *Investment Management and Financial Innovations*, 23(1), 154–171. https://doi.org/10.21511/imfi.23(1).2026.12 (CC BY 4.0). Dữ liệu/code: Zenodo 10.5281/zenodo.17707164.
- **Link**: file `papers/vietnam/vu_2026_imfi.pdf`. Mức đọc: abstract, method, kết quả backtest, kết luận.
- **Dữ liệu**: giá & volume mọi cổ phiếu VNINDEX 1/2015–2/2025; backtest 1/2023–2/2025.
- **Phương pháp**: Permutation Entropy & Permutation Transition Entropy (Bandt–Pompe) cho tín hiệu ngắn hạn; Continuing Overreaction (Byun et al. 2016) cho trung/dài hạn; tín hiệu long/short/neutral.
- **Kết quả**: momentum ngắn hạn gắn với entropy thấp (hành vi đồng bộ); CO trung–dài hạn âm (mean reversion); chiến lược tích hợp **Sharpe 3,96** vs VN-Index Sharpe 0,64 (return năm 9,60%, vol 14,97%, 1/2023–2/2025).
- **Hạn chế nghiêm trọng (đánh giá của tôi)**: backtest ~2 năm; có vị thế **short** (không khả thi trên cổ phiếu cơ sở VN); **không nêu phí, thuế, trượt giá, T+2, price limit**; tối ưu tham số m (embedding dimension) trên cùng giai đoạn backtest → in-sample. Sharpe 3,96 gần như chắc chắn là overfit/không thực thi được.
- **Liên quan**: ví dụ minh họa tốt cho phần "tại sao cần kỷ luật backtest" trong báo cáo; entropy là đặc trưng có thể thử làm covariate cho regime nhưng phải pre-register.
