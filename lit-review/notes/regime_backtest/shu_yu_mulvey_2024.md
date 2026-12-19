# Shu, Yu & Mulvey (2024) — Downside Risk Reduction Using Regime-Switching Signals: A Statistical Jump Model Approach

- **Trích dẫn:** Shu, Y., Yu, C. & Mulvey, J. M. (2024). Downside risk reduction using regime-switching signals: a statistical jump model approach. *Journal of Asset Management*, 25(5), 493–507. arXiv:2402.05272 (v3, 09/2024; tên cũ "Regime-Aware Asset Allocation: a Statistical Jump Model Approach").
- **Link:** https://arxiv.org/abs/2402.05272 (PDF: `papers/regime_backtest/shu_yu_mulvey_2024_jm.pdf`)
- **Mức đọc:** đọc full (22 trang).
- **Tầm quan trọng với dự án:** RẤT CAO — đây là thiết kế backtest gần như "mẫu" cho đề tài regime + dữ liệu ngày + chỉ số, có phí, có trễ giao dịch, có online inference đúng chuẩn.

## Ý chính
- Chiến lược **0/1**: 100% vào chỉ số khi regime suy ra là bull, 100% sang tài sản phi rủi ro khi bear (kế thừa Bulla et al. 2011).
- So sánh **statistical jump model (JM)** (Bemporad et al. 2018; Nystrup et al. 2020) với **Gaussian HMM 2 trạng thái** và buy-and-hold trên S&P 500, DAX, Nikkei 225, dữ liệu **ngày**, OOS 1990–2023.
- Regime identification là **không giám sát, mang tính diễn giải**: suy ra s_t từ x_t có ở cuối ngày t; lợi nhuận đến từ **persistence** của regime chứ không phải dự báo chuyển regime (trích Nystrup et al. 2015: mục đích "không phải dự báo chuyển regime, mà nhận ra khi chuyển regime đã xảy ra rồi hưởng lợi từ sự bền vững của quan hệ risk-return").

## Mô hình / thuật toán
- JM: min_{Θ,S} Σ_t ½‖x_t − θ_{s_t}‖² + λ Σ_t 1{s_{t−1} ≠ s_t}. λ = 0 → k-means; λ lớn → ít chuyển trạng thái. Tối ưu bằng coordinate descent: (i) cập nhật centroid Θ theo từng trạng thái, (ii) cập nhật dãy trạng thái S bằng dynamic programming (Viterbi-like) thời gian tuyến tính. Chạy 10 khởi tạo (k-means++), giữ nghiệm có objective nhỏ nhất.
- **Features (chỉ từ chuỗi lợi suất):** EWM downside deviation (halflife 10 ngày), EWM Sortino ratio (halflife 20 và 60 ngày), chuẩn hoá.
- **Huấn luyện:** cửa sổ 3000 ngày (~12 năm); JM refit mỗi 6 tháng; HMM refit hằng ngày (hmmlearn, 10 khởi tạo).
- **Online inference:** cố định Θ, chạy DP trên cửa sổ lookback 3000 ngày đến ngày t, lấy trạng thái cuối ŝ_t (không dùng dữ liệu t+1). HMM: Viterbi trên cửa sổ, lấy trạng thái cuối + median filter (rolling mean k ngày, ngưỡng 0.5).
- **Chọn λ (và k cho HMM) bằng time-series CV:** đầu mỗi tháng, với mỗi λ ứng viên, mô phỏng online-inference trên cửa sổ validation 8 năm trước đó (có trễ 1 ngày, phí 10bp), chọn λ có Sharpe cao nhất, dùng cho tháng kế tiếp. Ghi chú quan trọng (footnote 14): nên chọn mô hình dựa trên regime **online**, không dựa trên regime in-sample vì hai cái khác nhau.
- **Trễ giao dịch:** tín hiệu cuối ngày t áp dụng từ ngày t+2 (trễ 1 ngày). Kiểm định độ bền: trễ 5, 10 ngày.

## Kết quả (Table 4, OOS 1990–2023, phí 10bp một chiều)
| | S&P B&H | S&P HMM | S&P JM | DAX B&H | DAX HMM | DAX JM | Nikkei B&H | Nikkei HMM | Nikkei JM |
|---|---|---|---|---|---|---|---|---|---|
| CAGR | 10.2% | 8.5% | 11.2% | 6.8% | 6.4% | 8.6% | 0.8% | 2.5% | 4.7% |
| Vol | 18.2% | 11.3% | 13.1% | 22.1% | 14.0% | 16.4% | 23.4% | 16.0% | 17.1% |
| Sharpe | 0.48 | 0.54 | 0.68 | 0.30 | 0.35 | 0.44 | 0.12 | 0.19 | 0.31 |
| MDD | −55.2% | −28.9% | −26.6% | −72.7% | −40.5% | −39.4% | −79.1% | −48.6% | −45.3% |
| Turnover/năm | 0% | 141% | 44% | 0% | 246% | 170% | 0% | 290% | 72% |

- Số lần chuyển regime/năm (S&P, 1982–2023, tham số cố định): HMM k=0: 8.5; k=20: 2.0. JM λ=0: 9.7; λ=5: 2.7; λ=35: 0.8; λ=70: 0.5.
- Độ trễ phát hiện (latency) ~ nửa tháng ở COVID-2020; Nystrup et al. (2018) báo median latency 25 ngày lịch.
- Với trễ 5 ngày, HMM thua thị trường trên DAX/Nikkei, JM vẫn ≥ thị trường đến trễ 10 ngày.

## Giả định
K = 2; regime bền vững; phí 10bp một chiều cố định; tài sản phi rủi ro = T-bill 3 tháng; không short; dùng total return index (Bloomberg).

## Hạn chế (đánh giá của tôi + tác giả)
- **Không có kiểm định thống kê** cho chênh lệch Sharpe (không DSR, không SPA). Số cấu hình đã thử (features, halflife, lưới λ, độ dài cửa sổ 3000/8 năm) không được báo cáo → rủi ro data snooping/overfitting ở cấp thiết kế.
- Features cố định cho cả 3 thị trường (tốt cho robustness) nhưng halflife chọn thế nào không rõ.
- Lợi ích chủ yếu là **giảm drawdown**; cải thiện lợi suất phụ thuộc vào vài cuộc khủng hoảng lớn (2000–02, 2008, 2020, 2022) → số "sự kiện độc lập" nhỏ.
- Latency khiến bỏ lỡ hồi phục nhanh (V-shape, vd. 2020).
- Tác giả thừa nhận JM có thể hiểu sai dao động mạnh trong giai đoạn hỗn loạn kéo dài.

## Áp dụng cho VN/Úc
- **Rất khả thi** cho ASX200 (dữ liệu dài từ 1990s qua accumulation index XJO/XJT) và VN-Index (từ 2000, nhưng dữ liệu trước ~2007 rất mỏng; cửa sổ 3000 ngày + 8 năm validation là KHÔNG khả thi cho VN → phải rút ngắn cửa sổ, vd. 1000–1500 ngày, và nêu rõ).
- VN: biên độ giá ±7% (HOSE) làm lợi suất ngày bị "cắt" → feature downside deviation bị méo; cân nhắc dùng lợi suất nhiều ngày hoặc features dựa trên tỉ lệ cổ phiếu chạm sàn.
- VN: không có tài sản phi rủi ro giao dịch dễ dàng theo ngày; giả định lãi suất tiền gửi/ trái phiếu chính phủ ngắn hạn làm "risk-free" và **T+2 settlement** → trễ tối thiểu nên là ≥ 2 ngày.
- Phí VN nhiều khả năng cao hơn 10bp (phí môi giới + thuế khi bán; con số cụ thể CẦN XÁC MINH từ phần lit review đặc thù thị trường) → turnover thấp của JM càng quan trọng; nên chạy sensitivity theo nhiều mức phí.
- Đây là baseline tự nhiên để so với một mô hình Bayes online (vd. Bayesian HMM với filtering hoặc BOCPD).

## Kiến thức tiên quyết
k-means, dynamic programming (Viterbi), HMM cơ bản (EM/Baum–Welch, Viterbi), EWM statistics, khái niệm time-series CV.

## Code/package
- `jumpmodels` (Python, GitHub Yizhan-Oliver-Shu/jump-models; PyPI `jumpmodels`), `hmmlearn`.
