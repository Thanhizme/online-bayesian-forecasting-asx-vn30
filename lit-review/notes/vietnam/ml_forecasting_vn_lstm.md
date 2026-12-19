# ML/deep learning cho TTCK VN — 2 paper đọc được (ghi chung, chủ yếu để rút bài học phương pháp)

## 1. Phuoc, Anh, Tam & Nguyen (2024) — Applying machine learning algorithms to predict the stock price trend in the stock market – The case of Vietnam
- **Trích dẫn**: *Humanities and Social Sciences Communications*, 11, 393. https://doi.org/10.1057/s41599-024-02807-x (OA)
- **Link**: https://www.nature.com/articles/s41599-024-02807-x.pdf — file `phuoc_etal_2024_lstm_vn.pdf`. Mức đọc: abstract, method, kết quả.
- **Dữ liệu**: VN-Index + 31 mã (chủ yếu VN30), từ ngày niêm yết đến 31/12/2020 (train); test 1/1–1/4/2021 (**78 phiên**).
- **Phương pháp**: LSTM với SMA, MACD, RSI dự báo **giá đóng cửa (mức giá)**.
- **Kết quả**: "accuracy" = 1 − sai số % trên mức giá; ≥93% cho đa số mã (PNJ 97,7%; NVL thấp nhất 78,9%).
- **Phê bình**: dự báo **mức giá** → accuracy cao là tầm thường (random walk "giá mai = giá nay" cũng đạt ~98%); không có baseline naive, không có dự báo lợi suất/dấu, không backtest/phí; test 3 tháng thị trường tăng. Không chứng minh khả năng dự báo.

## 2. Luu, Nguyen & Pham (2020) — Time series prediction: A combination of LSTM and structural time series models
- **Trích dẫn**: *Science & Technology Development Journal – Economics, Law and Management*, 4(1), 500–515. https://doi.org/10.32508/stdjelm.v4i1.593 (CC BY)
- **Link**: file `stdj_seq2seq_vn30f.pdf`. Mức đọc: abstract, data, kết quả, backtest.
- **Dữ liệu**: 21 cổ phiếu thanh khoản 5/1/2015–19/1/2019 (965 train / 45 test); VN30F1M ngày: train 1/9/2017–13/11/2018, test 14/11/2018–15/5/2019 (120 phiên).
- **Phương pháp**: structural time series (Prophet-like trend/seasonality) + seq2seq LSTM; dùng dự báo để long/short VN30F1M.
- **Kết quả**: kết hợp cho MSE thấp hơn trong nhiều trường hợp; backtest VN30F1M: 1.000 → 1.159,2 (+15,9%) trong 120 phiên — **"we do not consider tax and transaction fee"**.
- **Phê bình**: không phí, test ngắn, không kiểm định thống kê (tác giả thừa nhận không làm được DM/SPA); có điểm tốt: dùng **VN30F** (short được, T+0) — đúng công cụ.

## Bài học cho dự án
- Literature ML ở VN phần lớn mắc lỗi: dự báo mức giá, không baseline, không phí, test ngắn, không walk-forward → dự án nổi bật nếu: dự báo lợi suất/xác suất regime, walk-forward, phí + T+2 + price limit, so sánh với naive & buy-and-hold, báo cáo mọi lần thử.
- Các paper ML khác thấy nhưng không đọc: PLoS ONE 2025 (LSTM/1D-CNN + mean-variance, VN-100, 2017–2024; RePEc pone0330547); IJFS 2023 "Machine Learning to Forecast Financial Bubbles in Stock Markets: Evidence from Vietnam" (doi 10.3390/ijfs11040133, tải tự động thất bại) — ghi manual.
