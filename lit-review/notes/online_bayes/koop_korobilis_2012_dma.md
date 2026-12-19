# Koop & Korobilis (2012) — Forecasting Inflation Using Dynamic Model Averaging

- **Trích dẫn:** Koop, G. & Korobilis, D. (2012). Forecasting inflation using dynamic model averaging. *International Economic Review* 53(3), 867–886. DOI: 10.1111/j.1468-2354.2012.00704.x. (Đọc bản working paper: Strathclyde Discussion Papers in Economics No. 11-19, 6/2009, sửa 11/2010.)
- **Link WP:** https://www.strath.ac.uk/media/1newwebsite/departmentsubject/economics/research/researchdiscussionpapers/2011/11-19Final.pdf — lưu tại `papers/online_bayes/koop_korobilis_2012_dma_inflation_wp.pdf`
- **Mức đọc:** đọc abstract, phương pháp (DMA/DMS, forgetting, EWMA), thiết lập, kết luận; lướt bảng kết quả.

## Ý tưởng chính
Đưa DMA (Raftery et al. 2010) vào kinh tế lượng dự báo: lạm phát Mỹ theo quý 1960Q1–2008Q4, 14 predictor → 2^14 mô hình. Thêm **Dynamic Model Selection (DMS)**: tại mỗi t dùng mô hình có xác suất cao nhất.

## Chi tiết kỹ thuật
- TVP regression cho từng mô hình với forgetting λ (thay ma trận Q_t); xác suất mô hình với forgetting α.
- **Diễn giải λ:** dữ liệu quý, λ = 0.99 → quan sát 5 năm trước nhận ~80% trọng số; λ = 0.95 → ~35%. Khoảng hợp lý λ ∈ (0.95, 0.99); benchmark 0.99 + phân tích độ nhạy.
- **Phương sai quan sát thay đổi theo thời gian** bằng **EWMA** (RiskMetrics): `Ĥ_{t+1|t} = κ Ĥ_{t|t-1} + (1−κ)(y_t − z_tᵀβ̂_t)²`, κ = 0.98 cho dữ liệu quý (RiskMetrics: 0.97 tháng, 0.94 ngày); tương đồng với UC-SV của Stock–Watson.
- Đánh giá: **log predictive likelihood**, MSFE, MAFE.

## Kết quả
DMA/DMS cải thiện dự báo đáng kể so với benchmark (hồi quy thường, TVP một mô hình, BMA tĩnh...); tập predictor tốt thay đổi mạnh theo thời gian.

## Giả định / Hạn chế
Forgetting chọn tay; EWMA thay cho SV đầy đủ; dữ liệu quý (ít quan sát).

## Áp dụng cho trading dữ liệu ngày VN/Úc
Mẫu kỹ thuật cho "DMA dự báo return/volatility VN-Index, ASX200" với predictor toàn cầu (return S&P500 đêm trước, VIX, USD, dầu, lãi suất) — diễn giải theo thời gian biến nào quan trọng. Dữ liệu ngày: κ ≈ 0.94, λ gần 1 hơn.

## Kiến thức tiên quyết
Kalman filter, BMA, EWMA volatility.

## Code
Chưa xác minh link code của tác giả. R `dma` cài đặt thuật toán gốc.
