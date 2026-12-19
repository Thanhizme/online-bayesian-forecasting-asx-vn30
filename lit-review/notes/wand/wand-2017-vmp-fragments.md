# Wand (2017) — Fast Approximate Inference for Arbitrarily Large Semiparametric Regression Models via Message Passing

## 1. Trích dẫn
- Wand, M. P. (2017). Fast approximate inference for arbitrarily large semiparametric regression models via message passing (with discussion). *Journal of the American Statistical Association*, 112(517), 137–168.
- DOI: https://doi.org/10.1080/01621459.2016.1197833 (đã kiểm tra trên Crossref).
- Bài có thảo luận của Tran & Blei, Tu, Reiss & Goldsmith, và Wood, kèm Rejoinder của tác giả.

## 2. Mức đọc
- **Partial:** đã đọc full §1–3, §5–7 và Rejoinder.
- §4.1: đọc định nghĩa từng fragment, đọc lướt các công thức natural parameter dài.
- Phần thảo luận của các discussant: chỉ đọc phần mở đầu và kết luận.

## 3. Câu hỏi nghiên cứu
Làm sao để viết thuật toán và code cho suy luận xấp xỉ nhanh của các mô hình semiparametric **lớn tuỳ ý**, theo cách chỉ phải suy dẫn và cài đặt một lần cho mỗi "khối"?

## 4. Mô hình & thuật toán

### Factor graph
- Joint density được viết thành tích các factor: $p(\theta,D)=\prod_j f_j(\theta_{\text{neighbors}(j)})$.
- Đồ thị là đồ thị hai phía (bipartite): một bên là các nút ngẫu nhiên (stochastic node), bên kia là các factor.

### Variational message passing (VMP), theo Minka (2005)
Message từ nút ngẫu nhiên đến factor:
$$m_{\theta_i\to f_j}(\theta_i) \propto \prod_{j'\ne j} m_{f_{j'}\to\theta_i}(\theta_i)$$

Message từ factor đến nút ngẫu nhiên:
$$m_{f_j\to\theta_i}(\theta_i)\propto \exp\{E_{f_j\to\theta_i}\log f_j\}$$

Khi hội tụ:
$$q^*(\theta_i)\propto\prod_j m_{f_j\to\theta_i}(\theta_i)$$

- VMP hội tụ về **cùng nghiệm** với MFVB.
- Các message nằm trong họ mũ (exponential family), nên thuật toán chỉ cần cập nhật **natural parameter vector**.

### Fragment
Một fragment gồm một factor và các nút láng giềng của nó. Bài liệt kê 8 fragment.
- **5 fragment cơ bản** (Gaussian response):
  1. Gaussian prior
  2. Inverse-Wishart prior
  3. Iterated Inverse G-Wishart (dùng cho prior Huang–Wand / Half-t)
  4. Gaussian penalization (cho spline / random effects)
  5. Gaussian likelihood
- **3 fragment cho generalized response:**
  1. Logistic, dùng cận Jaakkola–Jordan
  2. Probit, dùng biến phụ Albert–Chib
  3. Poisson, dùng non-conjugate VMP của Knowles–Minka cùng các cập nhật của Wand (2014)
- Hàm trung tâm $G_{VMP}$ tính $E_\theta[-\tfrac12(\theta^\top Q\theta - 2r^\top\theta + s)]$ từ natural parameter.

### Hệ quả thiết kế
- Khi đổi response từ Gaussian sang Bernoulli/Poisson, chỉ các fragment gần likelihood bị ảnh hưởng.
- Các message có thể được cập nhật theo lịch tuỳ ý, nên tính toán song song hoặc phân tán được.

## 5. Giả định
- Mean-field (dạng tích).
- Mô hình liên hợp (conjugate), hoặc có xấp xỉ cho các fragment không liên hợp.

## 6. Kết quả
- Minh hoạ group-specific curves cho dữ liệu tăng trưởng chiều cao vị thành niên (116 nam).
- Hồi quy phi tham số với response logistic, probit và Poisson trên dữ liệu mô phỏng: VMP ≤ 1,5 giây (code R chưa tối ưu), so với khoảng 1 phút của Stan MCMC. Độ khớp nhìn bằng mắt là tốt.
- Rejoinder thừa nhận đánh đổi giữa độ chính xác và tốc độ. Wand khuyến nghị dùng VMP cho thiết kế mô hình, chọn mô hình và các ứng dụng cần tốc độ, và dùng phương pháp chính xác hơn để báo cáo kết quả cuối.

## 7. Hạn chế
- Độ chính xác bị giới hạn bởi mean-field.
- Logistic qua Jaakkola–Jordan kém chính xác (đây là điểm paper 2025 khắc phục).
- Tác giả không cung cấp phần mềm. Infer.NET và BayesPy (Python) có hỗ trợ VMP.
- Phần "matrix streamlining" cho dữ liệu nhóm lớn vẫn phải tự làm, xem Menictas et al. (2023).

## 8. Áp dụng cho trading/regime
- **Kiến trúc module cho thư viện của Thanh.** Có thể thiết kế code theo fragment: prior, penalization (spline), likelihood (Gaussian / Student-t / Bernoulli / NB). Khi đó đổi likelihood, ví dụ sang Student-t qua biến phụ Gamma (đây sẽ là một fragment mới), không cần viết lại toàn bộ.
- **Sàng lọc nhanh.** Có thể fit hàng trăm mô hình nhanh, ví dụ mỗi cổ phiếu ASX200 một GAM dự báo volatility, hoặc nhiều tập covariate. Sau đó chỉ chạy SMC/MCMC cho vài mô hình được chọn. Phải **ghi log toàn bộ số mô hình đã thử** để kiểm soát multiple testing, theo đúng nguyên tắc dự án.
- Mô hình **heteroscedastic** (Menictas & Wand 2015) và mô hình có missing data đều nằm trong khung fragment này. Điều này hữu ích cho dữ liệu VN, vốn có ngày nghỉ và cổ phiếu bị tạm ngừng giao dịch.
- **Không dùng cho suy luận cuối** về rủi ro đuôi (tail risk), vì posterior VB quá hẹp.

## 9. Code
- Không có code của tác giả.
- Có supplementary material (các suy dẫn) trên trang tạp chí.
- Python: BayesPy (Luttinen 2016), được nhắc trong Rejoinder; tôi chưa kiểm tra package này.

## 10. Kiến thức tiên quyết
- Đã đọc Ormerod & Wand (2010).
- Họ mũ (exponential family) dạng natural parameter.
- Phân phối Gaussian đa biến viết theo $(\theta, \mathrm{vec}(\theta\theta^\top))$.
- Inverse-Wishart.
- Đồ thị có hướng không chu trình (DAG) và factor graph.
- Nên học **sau** khi đã hiểu Gibbs và MFVB. Bài này không bắt buộc cho việc tái hiện paper 2025.
