# Ghi chú ngắn: các tài liệu nền tảng của nhánh Wand (đã tải về, open access)

Các file nằm trong `lit-review/papers/wand/`. Tài liệu bị paywall hoặc là sách thì liệt kê ở `manual_download/wand.md`. Ký hiệu cột **Đọc**: "chính" nghĩa là đã đọc abstract cùng các mục phương pháp và kết luận; "abstract" nghĩa là mới đọc abstract hoặc intro.

---

## 1. Luts, Broderick & Wand (2014). Real-time semiparametric regression.
**JCGS 23(3):589–615** · DOI 10.1080/10618600.2013.810150 · arXiv:1209.3550 (`arxiv_1209.3550.pdf`)
**Đọc:** chính (§1–2.1, §4–6).

- Đây là **tiền thân trực tiếp** của paper 2025. Bài này làm **online MFVB**: mỗi quan sát mới chỉ cập nhật $y^\top y$, $X^\top y$, $X^\top X$ (hoặc $C^\top C$), sau đó chạy **một** vòng cập nhật coordinate ascent. Cách làm này purely online và rất nhanh.
  - Algorithm 2: online cho mô hình tuyến tính.
  - Algorithm 3–5: online cho mixed model / additive, sparse shrinkage (Laplace) và logistic (Jaakkola–Jordan).
- **Batch-based tuning (Algorithm 2′):** warm-up theo batch, chạy thêm một đoạn validation, rồi chẩn đoán hội tụ. Paper 2025 kế thừa nguyên quy trình này.
- **Kết quả:** với response Gaussian, độ chính xác từ tốt đến rất tốt. Với logistic, posterior của hệ số **quá hẹp**. Không có đảm bảo rằng kết quả online hội tụ về kết quả batch.
- **Liên hệ tài chính:** trang web realtime-semiparametric-regression.net từng chạy demo trực tiếp với giá cổ phiếu NASDAQ và LSE, ví dụ hồi quy phi tham số giá Microsoft theo giá Intel trong ngày. Hiện trang này không truy cập được (WebFetch thất bại).
  - **Phê bình:** hồi quy *mức giá* theo *mức giá* dễ cho kết quả giả (spurious regression, do chuỗi không dừng). Thanh nên dùng lợi suất, log-vol hoặc các biến đã chuẩn hoá. Chính tác giả cũng gọi các demo này là minh hoạ đơn giản.
  - Bài cũng dùng dữ liệu Việt Nam (`VietNamI`, khảo sát mức sống, không liên quan tài chính).
- **Hạn chế cho trading:** tham số tĩnh, không có forgetting. Phép chuẩn hoá biến lấy từ batch khởi tạo (cách này đúng, không look-ahead).

## 2. Fan, Leslie & Wand (2008). Generalised linear mixed model analysis via sequential Monte Carlo sampling.
**Electronic Journal of Statistics 2:916–938** · DOI 10.1214/07-EJS158 · arXiv:0810.1163 (`arxiv_0810.1163.pdf`)
**Đọc:** chính (§1–3, §6).

- **SMC sampler** (Del Moral et al. 2006) cho GLMM theo kiểu **batch**:
  - Dãy phân phối trung gian dạng tempering $\pi_s \propto \pi_0^{1-\gamma_s}\pi^{\gamma_s}$, với $\pi_0$ là xấp xỉ PQL.
  - Mỗi bước gồm reweight, resample khi ESS < N/2 (stratified resampling), rồi move bằng random-walk MH theo khối với covariance lấy từ $\pi_0$, bước nhảy chỉnh để tỉ lệ chấp nhận khoảng 20–30%.
- **Kết luận:** cạnh tranh được với MCMC, xử lý được hơn 300 tham số. Dùng lịch tempering tuyến tính.
- **Ý nghĩa:** đây là "tổ tiên" SMC trong nhóm Wand. Bài cho thấy nhóm Wand đã dùng SMC từ 2008 (David Leslie được cảm ơn trong paper 2025).
- **Điểm khác so với paper 2025:** dãy phân phối là tempering (nhân tạo), không phải theo dữ liệu đến dần.

## 3. Doucet & Johansen (2011). A tutorial on particle filtering and smoothing: fifteen years later.
Chương sách trong *Oxford Handbook of Nonlinear Filtering* (Crisan & Rozovskii, eds.), OUP · bản tác giả v1.1 (`Doucet_Johansen_2011_PF_tutorial.pdf`)
**Đọc:** chính (§1–3 lướt, §3.5–3.6, §4.4, phần kết luận).

- Mô hình state-space; SIS; resampling (multinomial, systematic, residual); ESS; bootstrap particle filter; auxiliary PF; smoothing.
- **§4.4 Resample–Move:** dùng kernel MCMC bất biến để "lắc" các particle sau resampling. Đây chính là bước move của paper 2025.
- **Cảnh báo quan trọng:**
  - Các thuật toán dựa trên toàn bộ đường đi $x_{1:n}$ sẽ suy biến khi $n$ lớn (path degeneracy).
  - **Tham số tĩnh** (state-space có kernel suy biến) làm các thuật toán chuẩn hỏng. Tác giả nói bài toán này "cannot be considered to have been solved in full generality".
- **Vai trò:** đây là tài liệu học SMC chính cho Thanh, nên đọc ở tuần 2.

## 4. Del Moral & Doucet (2002). Sequential Monte Carlo samplers.
Preprint arXiv:cond-mat/0212648 (`arxiv_cond-mat_0212648_...pdf`); bản tạp chí là Del Moral, Doucet & Jasra (2006), JRSS-B 68(3):411–436, DOI 10.1111/j.1467-9868.2006.00553.x.
**Đọc:** abstract và intro (bản preprint không có abstract dạng text).

- Khung tổng quát để lấy mẫu một **dãy phân phối** $\{\pi_n\}$, trong đó $\pi_n$ có thể là posterior với dữ liệu đến thời điểm $n$ hoặc một dãy tempering.
- Kernel ngược L (backward kernel) giúp giải thích vì sao trọng số chỉ là tỉ số $\pi_n/\pi_{n-1}$ khi bước move là kernel MCMC bất biến.
- Đây là cơ sở lý thuyết cho cả Fan et al. (2008) và paper 2025.

## 5. Fearnhead & Taylor (2013). An adaptive sequential Monte Carlo sampler.
**Bayesian Analysis 8(2):411–438** · DOI 10.1214/13-BA814 · arXiv:1005.1193 (`arxiv_1005.1193_...pdf`)
**Đọc:** abstract và intro.

- Thích nghi kernel MCMC trong SMC: chọn kernel và chỉnh tham số bước bằng tối ưu ngẫu nhiên online, dựa trên expected squared jumping distance.
- Paper 2025 nhắc tới bài này nhưng chọn cách đơn giản hơn (tỉ lệ chấp nhận khoảng 23%) để tránh các kiểu thất bại mới.
- **Áp dụng:** khi Thanh mở rộng sang likelihood Student-t hoặc NB (không có Gibbs), bài này cho cách tự động chỉnh bước move.

## 6. Kantas, Doucet, Singh, Maciejowski & Chopin (2015). On particle methods for parameter estimation in state-space models.
**Statistical Science 30(3):328–351** · DOI 10.1214/14-STS511 · arXiv:1412.8695 (`arxiv_1412.8695_...pdf`)
**Đọc:** abstract, §6.2 (online Bayes cho tham số tĩnh).

- **§6.2 là tài liệu then chốt để hiểu giới hạn của paper 2025:**
  - Gộp $\theta$ vào trạng thái thì thuật toán suy biến.
  - **Artificial dynamics** $\theta_{n+1}=\theta_n+\varepsilon$, hoặc kernel shrinkage (Liu & West), gây bias khó định lượng và cần tinh chỉnh nhiều.
  - **MCMC moves dựa trên sufficient statistics** (Storvik 2002, Fearnhead 2002, particle learning) vẫn **tích luỹ sai số Monte Carlo** theo thời gian, vì dãy posterior của tham số tĩnh không có tính quên theo cấp số mũ.
  - **SMC²** có chi phí mỗi bước tăng theo thời gian, nên không thật sự online.
- **Hệ quả cho Thanh:** với chuỗi dài (khoảng 5,000 ngày), cần chạy nhiều lần với seed khác nhau để đo phương sai Monte Carlo của online SMC. Forgetting có lợi thêm ở chỗ "khôi phục" một phần tính quên.

## 7. Carvalho, Johannes, Lopes & Polson (2010). Particle learning and smoothing.
**Statistical Science 25(1):88–106** · DOI 10.1214/10-STS325 · arXiv:1011.1098 (`arxiv_1011.1098_...pdf`)
**Đọc:** abstract và intro.

- **Particle learning (PL):**
  - Lọc trạng thái và học tham số tĩnh bằng cách mang theo **conditional sufficient statistics** như một phần của particle.
  - Dùng sơ đồ "resample rồi propagate" (fully adapted).
- Hai tác giả (Johannes, Polson) là nhà kinh tế lượng tài chính. PL được dùng nhiều cho stochastic volatility và mô hình có jump.
- **Áp dụng:** đây là đường mở rộng tự nhiên nếu Thanh thêm stochastic volatility hoặc hệ số thay đổi theo thời gian vào mô hình hồi quy. Cần nhớ cảnh báo về degeneracy ở mục 6.

## 8. Gramacy & Polson (2011). Particle learning of Gaussian process models for sequential design and optimization.
**JCGS 20:102–118** (theo reference list của paper 2025) · arXiv:0909.5262 (`arxiv_0909.5262_Gramacy_Polson.pdf`)
**Đọc:** abstract và intro.

- Dùng PL để cập nhật online hồi quy/phân loại Gaussian process, kèm chọn smoothing parameter online. Paper 2025 nhắc tới bài này như cách làm SMC cho "kriging".
- Code: R package `plgp` trên CRAN (theo paper).
- **Áp dụng:** GP là một lựa chọn thay cho spline. Tuy nhiên chi phí GP là $O(n^3)$, nên với khoảng 5,000 ngày cần xấp xỉ.

## 9. Huang & Wand (2013). Simple marginally noninformative prior distributions for covariance matrices.
**Bayesian Analysis 8(2):439–452** · DOI 10.1214/13-BA815 (`Huang_Wand_2013_BA_priors.pdf`, bản từ kho OPUS của UTS)
**Đọc:** abstract và §1–2.

- Prior covariance được viết dưới dạng hỗn hợp tỉ lệ: Inverse-Wishart với các Inverse-Gamma riêng cho từng chiều.
  - Mọi độ lệch chuẩn có phân phối Half-t.
  - Với $\nu=2$, mọi hệ số tương quan có phân phối Uniform(−1,1).
- Vẫn giữ tính Gibbs và tính MFVB giống Inverse-Wishart. Paper 2025 dùng prior này ở §3.3.
- **Áp dụng:** prior cho covariance của random intercept/slope trong mô hình panel cổ phiếu (Ý tưởng 4).

## 10. Wand & Ormerod (2008). On semiparametric regression with O'Sullivan penalized splines.
**ANZJS 50(2):179–198** · DOI 10.1111/j.1467-842X.2008.00507.x · arXiv:0707.0143 (`arxiv_0707.0143_...pdf`)
**Đọc:** abstract và §1–2.

- Biểu thức chính xác cho ma trận phạt O'Sullivan, cách chuyển sang dạng mixed model $Z$ chuẩn tắc, và có code R/BUGS.
- So với P-splines, O'Sullivan splines có hành vi biên tự nhiên hơn (giống smoothing spline).
- Đây là basis mặc định trong mọi ví dụ của paper 2025 (K = 17 hoặc 37).
- **Áp dụng:** khi cài đặt bằng Python, dịch §4 (code R) sang Python. Knots phải được đặt từ dữ liệu warm-up.

## 11. Blei, Kucukelbir & McAuliffe (2017). Variational inference: a review for statisticians.
**JASA 112:859–877** (theo reference list của Menictas et al. 2023) · arXiv:1601.00670 (`arxiv_1601.00670_...pdf`)
**Đọc:** abstract.

- Tổng quan về VI: mean-field, CAVI, VI cho họ mũ, stochastic VI, các vấn đề còn mở.
- Có thể dùng thay hoặc bổ sung cho Ormerod & Wand (2010) theo góc nhìn học máy.

## 12. Polson, Scott & Windle (2013). Bayesian inference for logistic models using Pólya-Gamma latent variables.
**JASA 108:1339–1349** (theo reference list của Murru & Wand) · arXiv:1205.0310 (`arxiv_1205.0310_...pdf`)
**Đọc:** abstract.

- Data augmentation bằng Pólya-Gamma: với logistic và NB, likelihood trở thành Gaussian khi điều kiện trên biến phụ. Nhờ đó có **Gibbs sampler chính xác**, không cần MH. Có R package `BayesLogit`.
- **Áp dụng quan trọng:** dùng PG có thể thay random-walk MH trong Algorithm 7–8 của paper 2025 bằng một bước Gibbs. Tuy vậy biến phụ $\omega_i$ gắn với từng quan sát, nên vẫn phải lưu toàn bộ dữ liệu. Đây là một biến thể đáng thử cho Ý tưởng 2–3 (dự báo ngày "crash" theo dạng nhị phân, hoặc count).

## 13. Winn & Bishop (2005). Variational message passing.
**JMLR 6:661–694** (`Winn_Bishop_2005_JMLR_VMP.pdf`)
**Đọc:** abstract.

- Thuật toán VMP tổng quát cho mô hình conjugate-exponential trên Bayesian network, cùng phần mềm VIBES.
- Là gốc của Wand (2017).

## 14. Adams & MacKay (2007). Bayesian online changepoint detection.
arXiv:0710.3742 (`arxiv_0710.3742_Adams_MacKay_BOCPD.pdf`)
**Đọc:** abstract và intro. Bài không nằm trong reference list của Wand; tôi đưa vào vì liên quan trực tiếp tới regime.

- Tính online phân phối của "run length", tức là thời gian kể từ changepoint gần nhất, bằng message passing.
- Giả định tham số trước và sau changepoint độc lập. Thiết kế module: dùng được với bất kỳ mô hình nào có predictive dạng đóng.
- **Áp dụng:** kết hợp với mô hình semiparametric Gaussian. Predictive dạng đóng có được khi cố định $\sigma_u^2$, hoặc dùng predictive từ SMC. Đây là baseline và cũng là thành phần cho Ý tưởng 2.

## 15. Sách mở dùng để học
- **Gelman et al. (2014) BDA3** (`Gelman_etal_BDA3.pdf`, bản PDF phi thương mại do tác giả đăng).
  - Chương nên đọc: Ch. 1–3 (cơ bản), Ch. 5 (hierarchical), §10.4 (importance sampling), Ch. 11–12 (Gibbs, MH, HMC), §13.7 (VI), Ch. 14 (hồi quy), Ch. 17 (robust/Student-t), Ch. 20 (basis function models, tức spline Bayes).
  - Đã xác minh mục lục trong file PDF.
- **Särkkä (2013) Bayesian Filtering and Smoothing**, CUP (`Sarkka_2013_..._online.pdf`, bản cá nhân do tác giả đăng).
  - Ch. 3 "Batch and recursive Bayesian estimation": hồi quy tuyến tính đệ quy, rồi drift model, rồi Kalman.
  - Ch. 4: Kalman filter. Ch. 7: particle filter. Ch. 12: ước lượng tham số.
  - Đã xác minh mục lục.
