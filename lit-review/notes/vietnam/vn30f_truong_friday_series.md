# Chuỗi 3 paper của Truong, Friday & Nguyen về VN30F (2021–2022, MDPI)

Ghi chung vì cùng nhóm tác giả, cùng dữ liệu, cùng phương pháp (OLS/GARCH/EGARCH/ARDL trên VN30-Index ngày). Peer review: có (MDPI, open access CC BY).

## 1. Truong & Friday (2021) — The Impact of the Introduction of Index Futures on the Daily Returns Anomaly in HOSE
- *International Journal of Financial Studies* 9(3): 43. https://doi.org/10.3390/ijfs9030043 — file `ijfs_2021_index_futures_daily_anomaly_hose.pdf`. Mức đọc: abstract, data, kết quả.
- Dữ liệu: VN30-Index ngày 6/2/2012–31/12/2019; VN30F ra mắt 10/8/2017.
- Kết quả: hiệu ứng **thứ Hai âm** có trước khi có futures, **biến mất sau** khi có VN30F → futures cải thiện hiệu quả (theo tác giả). Thống kê mô tả ghi std lợi suất ngày 0,004574 — **thấp bất thường** cho VN30 (thường ~1–1,5%/ngày) → có thể dùng log10 hoặc lỗi; cần thận trọng.

## 2. Nguyen, Truong & Friday (2022) — Expiration-Day Effects of Index Futures in a Frontier Market
- *IJFS* 10(1): 3. https://doi.org/10.3390/ijfs10010003 — file `ijfs_2022_expiration_day_vn30f.pdf`.
- Dữ liệu: VN30-Index ngày 10/8/2017–30/6/2020.
- Kết quả: lợi suất ngày đáo hạn **thấp hơn 0,13%** so với ngày khác (sig 5%, GARCH/EGARCH); không ảnh hưởng volatility và volume.

## 3. Truong, Friday & Nguyen (2022) — The Effects of Index Futures Trading Volume on Spot Market Volatility
- *Risks* 10(12): 234. https://doi.org/10.3390/risks10120234 — file `risks_2022_futures_volume_spot_vol_hose.pdf`.
- Dữ liệu: volume VN30F 10/8/2017–10/8/2022.
- Phương pháp: ARDL bounds test + ECM.
- Kết quả: volume futures ↑ → volatility spot ↑ cả ngắn và dài hạn; tốc độ điều chỉnh về cân bằng 5,54%/ngày. Thông tin bối cảnh: cuối 2019, NĐT cá nhân chiếm **85,8%** khối lượng giao dịch (dẫn Truong et al. 2021).

## Hạn chế chung
Mô hình dummy/ARDL đơn giản, nhiều kiểm định trên cùng dữ liệu (multiple testing), không có kiểm định với chi phí; giai đoạn ngắn sau 2017.

## Liên quan dự án
- **Lịch đáo hạn VN30F (thứ Năm tuần 3)** là biến lịch cần kiểm soát khi backtest chiến lược VN30/VN30F; roll futures nên tránh ngày đáo hạn.
- Volume VN30F (đầu cơ cá nhân) là ứng viên covariate cho regime volatility.
- Có futures từ 8/2017 → mọi chiến lược hedge/short chỉ backtest được từ 2017; trước đó long-cash.
