# Shu, Yu & Mulvey (2024b) — Dynamic Asset Allocation with Asset-Specific Regime Forecasts

- **Trích dẫn:** Shu, Y., Yu, C. & Mulvey, J. M. (2024). Dynamic Asset Allocation with Asset-Specific Regime Forecasts. arXiv:2406.09578 (v2, 08/2024). (Nơi đăng chính thức: chưa xác minh — trích dẫn theo bản arXiv.)
- **Link:** https://arxiv.org/abs/2406.09578 (PDF: `papers/regime_backtest/shu_mulvey_2024_assetspecific.pdf`)
- **Mức đọc:** đọc một phần (phần 1–3.2, toàn bộ kết quả mục 5.1–5.2; lướt mục 3.3–4).

## Ý chính
- Tách bài toán regime thành 2 bước: **identification** (không giám sát — JM gắn nhãn bull/bear cho quá khứ, chỉ dùng dữ liệu đến hiện tại) và **forecasting** (có giám sát — XGBoost dự báo nhãn ngày mai từ features lợi suất + 5 macro-features: lợi suất Treasury 2 năm, độ dốc 10y–2y, VIX, …, tất cả là EWMA của thay đổi).
- Lập luận: nhãn regime = phiên bản "làm mượt mạnh" của lợi suất → **signal-to-noise cao hơn** dự báo lợi suất trực tiếp. λ của JM điều khiển SNR của nhãn.
- Điểm phương pháp luận quan trọng (footnote 8): các nghiên cứu trước (Uysal & Mulvey 2021; Gu & Mulvey 2021) gắn nhãn regime **một lần trên toàn bộ dữ liệu đến cuối kỳ test** → look-ahead bias; bài này fit nhãn chỉ với dữ liệu quá khứ.
- Chọn λ theo từng tài sản bằng time-series CV, tiêu chí Sharpe của chiến lược 0/1 trên validation; giữ λ 6 tháng.

## Kết quả (OOS 2007–2023, phí 5bp một chiều)
- Chiến lược 0/1 từng tài sản (Sharpe): LargeCap B&H 0.50 → JM 0.59 → JM-XGB 0.79; EM 0.20 → 0.65 → 0.85; Gold 0.43 → 0.12 → 0.31 (giảm do ra khỏi thị trường >60% thời gian). MDD LargeCap −55.25% → −24.78% → −17.69%.
- Danh mục 12 tài sản: MinVar Sharpe 0.70 → 1.12 (MDD −19.3% → −7.1%); MV 0.37 → 1.02; EW 0.51 → 0.91; 60/40: 0.57. Turnover tăng (MV JM-XGB 9.12/năm).
- Tương quan dự báo–thực tế của lợi suất: tổng thể 2.43% (EM 6.02%, HighYield 10.54%) — nhỏ nhưng dương; EWMA thuần thường âm.

## Hạn chế
- Không kiểm định thống kê / không điều chỉnh multiple testing; nhiều lựa chọn thiết kế (features, halflife, lưới λ 0–100, smoothing xác suất XGBoost) → rủi ro overfitting cấp nghiên cứu.
- Lợi ích Sharpe một phần đến từ vài giai đoạn khủng hoảng (2008, 2020, 2022).
- Macro-features Mỹ (VIX, Treasury) — cần tương đương cho VN/Úc.

## Áp dụng VN/Úc
- Ý tưởng "cluster-then-classify" có thể áp dụng cho từng cổ phiếu lớn VN30/ASX top-20 hoặc chỉ số ngành.
- Macro-features thay thế: Úc — lợi suất trái phiếu chính phủ Úc 2y/10y, chỉ số biến động S&P/ASX 200 VIX (A-VIX); VN — lãi suất liên ngân hàng, tỷ giá USD/VND, dòng tiền khối ngoại (cần kiểm tra khả năng có dữ liệu ngày).
- Dễ biến thành một phương pháp "ML" trong bộ 3 phương pháp; có thể đặt cạnh mô hình Bayes (thay XGBoost bằng hồi quy logistic Bayes online → có xác suất dự báo hiệu chỉnh).

## Kiến thức tiên quyết
Jump model, gradient boosting (XGBoost), tối ưu Markowitz (cvxpy), time-series CV.

## Code/package
`jumpmodels`, `xgboost`, `cvxpy`.
