# Ormerod & Wand (2010) — Explaining Variational Approximations

## 1. Trích dẫn
- Ormerod, J. T., & Wand, M. P. (2010). Explaining variational approximations. *The American Statistician*, 64(2), 140–153.
- DOI: https://doi.org/10.1198/tast.2010.09058 (đã kiểm tra trên Crossref).

## 2. Mức đọc
Đọc full (15 trang).

## 3. Câu hỏi / mục tiêu
Bài này là bài giải thích, không đưa ra phương pháp mới. Mục tiêu là trình bày variational approximation bằng ngôn ngữ thống kê, thay cho cách viết của khoa học máy tính, thông qua các ví dụ quen thuộc với dân thống kê.

## 4. Mô hình & thuật toán chính

### Density transform (KL)
Với mọi mật độ $q$:
$$\log p(y) = \int q\log\frac{p(y,\theta)}{q(\theta)}\,d\theta + \mathrm{KL}\big(q\,\|\,p(\cdot\mid y)\big) \ge \log \underline{p}(y;q).$$
Cực đại hoá cận dưới (ELBO) tương đương với cực tiểu hoá KL.

### Mean-field (product density)
Giả định $q(\theta)=\prod_i q_i(\theta_i)$. Nghiệm tối ưu là
$$q_i^*(\theta_i) \propto \exp\{E_{-\theta_i}\log p(y,\theta)\} \propto \exp\{E_{-\theta_i}\log p(\theta_i\mid\text{rest})\}.$$
Như vậy VB dùng cùng các full conditional với Gibbs. Thuật toán coordinate ascent (Algorithm 1):
- cập nhật lần lượt từng $q_i$;
- dừng khi ELBO tăng không đáng kể;
- ELBO tăng đơn điệu và hội tụ về một cực trị địa phương.

### Các ví dụ trong bài
1. **Normal random sample.** $q(\mu)$ là Normal và $q(\sigma^2)$ là Inverse-Gamma. Hai tham số $B_{q(\sigma^2)}$ và $\sigma^2_{q(\mu)}$ được cập nhật qua lại.
2. **Bayesian LMM** (Algorithm 3). Với $q(\beta,u)\,q(\sigma^2)$, ta được $q(\beta,u)=N$ và $q(\sigma^2)$ là tích các Inverse-Gamma. Phần tách thành tích các IG là hệ quả của mô hình (induced factorization), không phải giả định thêm. Kết quả rất gần MCMC trên dữ liệu Orthodont.
3. **Probit.** Dùng biến phụ Albert–Chib $a_i\sim N(x_i^\top\beta,1)$. Cập nhật $\mu_{q(a)}$ dùng tỉ số $\phi/\Phi$.
4. **Finite normal mixture** (Algorithm 5). Dirichlet–Normal–IG với "responsibilities" $\omega_{ik}$, giống EM, minh hoạ trên dữ liệu geyser.
5. **Parametric (Gaussian) transform cho Poisson regression.** ELBO có dạng đóng $y^\top X\mu - 1^\top\exp(X\mu + \tfrac12\mathrm{diag}(X\Sigma X^\top)) - \dots$, tối ưu bằng Newton–Raphson.
6. **Tangent transform.** Jaakkola–Jordan cho logistic: $-\log(1+e^x)\ge A(\xi)x^2 - x/2 + C(\xi)$. Nghiệm Gaussian lặp kiểu EM, với $\xi^2 = \mathrm{diag}(X(\Sigma+\mu\mu^\top)X^\top)$.
7. **Frequentist.** Gaussian variational approximation (GVA) cho Poisson mixed model.

## 5. Giả định
- Dạng tích (mean-field) hoặc một họ tham số cho $q$.
- Thường cần prior liên hợp (conjugate) để có cập nhật dạng đóng.

## 6. Kết quả
Bài chỉ minh hoạ, không có so sánh có hệ thống. VB hội tụ nhanh và gần với posterior "exact" trong các ví dụ Gaussian. Bài **không bàn về độ chính xác**, các tác giả nói rõ điều này.

## 7. Hạn chế
- Mean-field bỏ tương quan hậu nghiệm, nên **phương sai posterior thường bị đánh giá thấp**. Paper 2025 và Menictas et al. (2023) cho thấy rõ hiện tượng này.
- Chỉ đạt được cực trị địa phương. Với mixture/regime, nghiệm phụ thuộc vào cách khởi tạo.

## 8. Áp dụng cho trading/regime
- **VB mixture (Algorithm 5) là mô hình regime tĩnh đơn giản nhất.** Lợi suất ngày được mô hình hoá như hỗn hợp K = 2–3 Gaussian (calm/turbulent), và $\omega_{tk}$ là xác suất ngày $t$ thuộc regime $k$.
  - Điểm cần sửa: thêm phụ thuộc Markov giữa các ngày (HMM, Hamilton 1989), vì mixture i.i.d. bỏ qua tính bám dính (persistence) của regime.
  - Có thể chạy online theo kiểu sufficient statistics như Luts et al. (2014).
- **VB làm baseline nhanh** cho online SMC. Khi dùng khoảng tin cậy VB để định cỡ vị thế, cần nhớ rằng posterior VB quá hẹp. Kết quả là vị thế quá lớn và rủi ro bị đánh giá thấp.
- Nên dùng VB/VMP để **sàng lọc nhanh nhiều đặc tả**, ví dụ nhiều cổ phiếu ASX200 hoặc nhiều tập covariate. Sau đó báo cáo kết quả cuối bằng SMC/MCMC, theo đúng khuyến nghị của Wand (2017, Rejoinder).

## 9. Code
Không có code đi kèm. Các thuật toán ngắn và có thể tự cài trong vài chục dòng.

## 10. Kiến thức tiên quyết
- KL divergence, bất đẳng thức Jensen.
- Phân phối liên hợp, khái niệm full conditional (Gibbs).
- Thuật toán EM. Thanh có thể đã gặp EM khi ước lượng mixture hoặc GARCH bằng MLE.
- Tài liệu bổ trợ: Blei, Kucukelbir & McAuliffe (2017), arXiv 1601.00670 (đã tải).
