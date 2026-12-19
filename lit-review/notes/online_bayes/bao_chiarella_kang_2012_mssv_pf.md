# Bao, Chiarella & Kang (2012) — Particle Filters for Markov Switching Stochastic Volatility Models

- **Trích dẫn:** Bao, Y., Chiarella, C. & Kang, B. (2012). *Particle Filters for Markov Switching Stochastic Volatility Models*. Quantitative Finance Research Centre, University of Technology Sydney, Research Paper 299 (01/2012).
- **Link:** https://www.uts.edu.au/sites/default/files/qfr-archive-03/QFR-rp299.pdf — lưu tại `papers/online_bayes/bao_chiarella_kang_2012_pf_mssv_uts_qfr299.pdf`
- **Mức đọc:** đọc full (bài ngắn ~20 trang): mô hình, thuật toán APF, mô phỏng, ứng dụng AUD/KRW, kết luận.
- **Ghi chú:** working paper của **UTS** (Carl Chiarella — Finance Discipline, UTS Business School) — liên hệ địa phương hữu ích cho Thanh.

## Ý tưởng chính
Học online **Markov-switching SV (MSSV)** bằng **auxiliary particle filter**, cải tiến Carvalho & Lopes (2007): thay **kernel smoothing kiểu Liu–West** cho xác suất chuyển regime bằng **phân phối Dirichlet được cập nhật liên tục** (đếm số lần chuyển trạng thái trong từng particle — tức là sufficient statistics kiểu Storvik/PL cho ma trận chuyển). Lý do: Liu–West chỉ ước lượng tốt khi xác suất chuyển regime thấp; Dirichlet xử lý được cả khi chuyển regime thường xuyên.

## Mô hình
- `y_t = exp(x_t/2) V_t`; `x_t = α_{s_t} + φ x_{t-1} + σ W_t`; `s_t ∈ {1..k}` Markov với `p_ij`.
- Định danh (identifiability): `α_{s_t} = γ_1 + Σ_{j≥2} γ_j I(s_t ≥ j)`, γ_j > 0 (regime j có volatility cao hơn) — tránh label switching.
- Tham số: γ, σ², φ (học bằng kernel shrinkage Liu–West), `p_ij` (học bằng Dirichlet cập nhật).

## Thuật toán (lời)
Mỗi particle mang (Θ, x_t, s_t, đếm chuyển trạng thái). Mỗi bước: (1) tính điểm dự báo µ_{t+1} (x, s), trọng số tiên nghiệm theo `p(y_{t+1} | µ_{t+1}, m(Θ))` — bước "auxiliary"; (2) resample (systematic); (3) rút Θ mới từ kernel shrinkage (cho γ, σ², φ) và từ Dirichlet (cho p_ij); (4) propagate s_{t+1}, x_{t+1}; (5) trọng số hiệu chỉnh `p(y_{t+1}|x_{t+1}) / p(y_{t+1}|µ_{t+1})`.

## Kết quả
- Mô phỏng: ước lượng được mô hình với xác suất chuyển regime tương đối cao.
- Thực nghiệm: tỷ giá **AUD/KRW ngày 02/01/1995–31/12/1999** (bao gồm khủng hoảng tài chính châu Á 1997): đường posterior (mode, quantile 10%/90%) của γ_1, γ_2, σ², φ, p_11, p_22 theo thời gian (Figure 11); p_11, p_22 ~0.95–0.99. Kết quả chủ yếu mô tả (không có backtest/dự báo out-of-sample định lượng).

## Giả định
2 regime (k = 2 trong ứng dụng), Gauss có điều kiện, không leverage.

## Hạn chế
- Vẫn dùng Liu–West cho các tham số liên tục → thiên lệch như Kantas et al. (2015) và SMC² cảnh báo.
- Không so sánh với SMC²/MCMC; không đánh giá dự báo; nhạy prior (bài thừa nhận Carvalho–Lopes nhạy prior).

## Áp dụng cho trading dữ liệu ngày VN/Úc
- Gần như đúng mô hình mong muốn: **xác suất regime volatility cao `P(s_t = 2 | y_{1:t})`** → giảm exposure. Áp dụng thẳng cho VN-Index (có khủng hoảng 2008, 2011, 2020, 2022) và ASX200 (2008, 2020).
- Đề tài có novelty: **kiểm định độ tin cậy** của MSSV-APF học online (Liu–West + Dirichlet) so với SMC² trên VN/Úc, và hệ quả với tín hiệu giao dịch.

## Kiến thức tiên quyết
SV, Markov switching (Hamilton), APF, Liu–West, Dirichlet–multinomial conjugate.

## Code
Không có code công khai được nêu trong bài.
