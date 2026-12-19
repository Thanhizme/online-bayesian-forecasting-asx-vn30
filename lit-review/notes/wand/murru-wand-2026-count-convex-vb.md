# Murru & Wand (2025/2026, preprint) — Variational Inference for Count Response Semiparametric Regression: A Convex Solution

## 1. Trích dẫn
- Murru, V., & Wand, M. P. *Variational inference for count response semiparametric regression: A convex solution.* arXiv:2510.12356 [stat.ME].
  - v1: 14/10/2025. v3: 24/02/2026 (bản PDF trong thư mục có ngày 23/02/2026).
  - **Chưa có journal reference** (đã kiểm tra trang arXiv).
  - Link: https://arxiv.org/abs/2510.12356
- Movies minh hoạ: https://matt-p-wand.net/M+Wmovies.html (theo footnote trong paper; chưa truy cập).
- Tài trợ: ARC DP230101179.

## 2. Mức đọc
**Full phần chính** (§1–6, 16 trang). Đã đọc supplement S.1–S.3. Bỏ qua phần chứng minh chi tiết S.4 trở đi.

## 3. Câu hỏi nghiên cứu
Làm sao suy luận variational cho hồi quy semiparametric với **response dạng đếm** (Negative Binomial) sao cho:
- mọi bài toán con đều **lồi** (ổn định số; cách fixed-form của Luts & Wand 2015 thất bại 13,6% số lần);
- mọi cập nhật đều ở **dạng đóng**;
- có phiên bản **real-time purely online**?

## 4. Mô hình & thuật toán
Mô hình:
$$y_i\mid\beta,u,\kappa \sim \text{NB}\big(\exp\{(X\beta+Zu)_i\},\kappa\big),\qquad \alpha_i\mid\cdot\sim\text{Pólya-Gamma}\big(y_i+\kappa,\ (X\beta+Zu)_i-\log\kappa\big)$$
- $u$ là hệ số spline/random effect, có $\sigma_j\sim$ Half-Cauchy.
- **$\kappa$ (shape) có prior rời rạc** trên một tập hữu hạn $\mathcal K$, ví dụ 50 giá trị theo cấp số nhân.
- Pólya-Gamma augmentation (Polson, Scott & Windle 2013) làm likelihood trở thành Gaussian theo $(\beta,u)$ khi điều kiện trên $\alpha$.
- **Structured MFVB:** dùng $q(\beta,u,a\mid\kappa)\,q(\sigma^2,\alpha\mid\kappa)\,q(\kappa)$. Với mỗi $\kappa$ chạy một MFVB lồi (Algorithm 1), rồi lấy trung bình theo $q^*(\kappa)\propto p(\kappa)\exp\{\ell(\kappa)\}$, tức là Bayesian model averaging theo kiểu variational.

Cập nhật chính, sử dụng $\lambda_{JJ}(x)=\tanh(x/2)/(4x)$:
$$\mu_{q(\alpha|\kappa)} = 2(y+\kappa)\odot\lambda_{JJ}(c),\quad \Sigma_q = \{C^\top\mathrm{diag}(\mu_{q(\alpha)})C + M_q\}^{-1},\quad \mu_q = \Sigma_q\{\tfrac12(C^\top y-\kappa C^\top 1)+\log\kappa\, C^\top\mu_{q(\alpha)}\},$$
$$c \leftarrow \sqrt{\mathrm{diag}(C\Sigma_qC^\top)+(C\mu_q-\log\kappa)^2}.$$

**Algorithm 2 (online).** Các bước:
1. Batch warm-up.
2. Với mỗi quan sát mới:
   - cập nhật các sufficient statistics như $C^\top y$, $C^\top\mathrm{diag}(\lambda_{JJ}(c))C$, $1^\top\log\Gamma(y+\kappa)$, …;
   - với quan sát mới, tham số $c_{new}$ được tính từ $q$ **hiện tại** rồi giữ cố định.
3. **Thu hẹp dần tập atom** $\mathcal K_n$ về quanh trung bình của $q^*_{warm}(\log\kappa)$ với bán kính $\tau\sigma\sqrt{n_{warm}/n}$, $\tau=3.5$, giữ tối thiểu khoảng 5 atom. Lý do: nếu giữ nguyên $\mathcal K$ thì khối xác suất dồn về hai đầu, và tác giả nói chưa giải thích được hiện tượng này.

## 5. Giả định
- Mean-field có cấu trúc.
- $\kappa$ rời rạc.
- Dữ liệu độc lập có điều kiện.
- Tham số tĩnh.
- Bản online "đóng băng" các tham số biến phân của quan sát cũ.

## 6. Kết quả
**Mô phỏng NB additive** ($n=500$, $\kappa_{true}=3.8$, $K=17$):
- Accuracy so với MCMC (JAGS): khoảng 89–94% cho hàm hồi quy, 73–80% cho $\sigma_j$, 99% cho $\kappa$.
- Tốt hơn Luts & Wand (2015), nhất là với $\kappa$.
- Tốc độ: 2,1 s, so với 117,8 s của MCMC.

**Online** ($n=1000$, $K=37$, $\kappa_{true}\in\{5,10,20,40\}$):
- Hàm trung bình online gần với batch.
- $n_{warm}=100$ là đủ, trừ một trường hợp cần 200.
- "High quality real-time inference for $\kappa$ appears to be out of reach."

**Dữ liệu thật:** số hạt phấn ragweed hằng ngày, $n=334$, có spline riêng cho từng năm. MFVB hơi hẹp hơn MCMC.

## 7. Hạn chế
- Vẫn là VB nên có sai số mean-field.
- $\kappa$ online kém.
- Heuristic thu hẹp atom chưa có lý thuyết.
- Tham số tĩnh.
- Không có so sánh với online SMC (paper 2025). Đây là khoảng trống có thể tận dụng.

## 8. Áp dụng cho trading/regime (dữ liệu ngày VN & Úc)
- **Response count tự nhiên:**
  - (VN) số mã chạm trần / chạm sàn trên HOSE mỗi ngày. Biên độ cụ thể cần kiểm tra trong notes/vietnam.
  - (ASX) số cổ phiếu ASX200 có $|r_{it}| > 3\hat\sigma_{it}$.
  - Số mã tăng giá trong VN30 (cũng có thể mô hình là binomial).
- Overdispersion rất lớn vào ngày khủng hoảng (rất nhiều mã cùng chạm sàn), nên NB phù hợp hơn Poisson. $\kappa$ thấp nghĩa là stress cao. Có thể dùng **$\kappa$ thay đổi theo thời gian** làm chỉ báo regime, nhưng như vậy phải sửa giả định tham số tĩnh, ví dụ bằng forgetting cho các sufficient statistics.
- **Covariate:** lợi suất chỉ số trễ, realized vol, số mã chạm sàn ngày hôm trước (tự hồi quy dạng count, giống INGARCH), thứ trong tuần, ngày sau Tết. Spline cho các hiệu ứng phi tuyến.
- **Phần cần sửa:**
  1. Chuỗi count có tự tương quan, nên phải đưa lag vào covariate.
  2. Forgetting.
  3. Kiểm tra độ chính xác của online VB so với SMC.
- Đây là cơ sở cho **Ý tưởng 3** trong file tổng hợp.

## 9. Code
Không có code công khai (đã tìm trên trang cá nhân của Wand và trang các R package). Movies có trên matt-p-wand.net.

## 10. Kiến thức tiên quyết
- Phân phối Negative Binomial.
- Pólya-Gamma augmentation (Polson et al. 2013, arXiv 1205.0310, đã tải).
- Cận Jaakkola–Jordan (Ormerod & Wand 2010 §3.1).
- MFVB, structured MFVB (Wand et al. 2011 §3.1 — xem manual_download).
- Penalized splines.
