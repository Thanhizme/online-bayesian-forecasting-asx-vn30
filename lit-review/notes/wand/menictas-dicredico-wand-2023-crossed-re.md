# Menictas, Di Credico & Wand (2023) — Streamlined Variational Inference for Linear Mixed Models with Crossed Random Effects

## 1. Trích dẫn
- Menictas, M., Di Credico, G., & Wand, M. P. (2023). Streamlined variational inference for linear mixed models with crossed random effects. *Journal of Computational and Graphical Statistics*, 32(1), 99–115.
- DOI: https://doi.org/10.1080/10618600.2022.2096622 (đã kiểm tra qua Crossref; bản online xuất bản 2022). Có supplementary material trên trang của tạp chí JCGS.

## 2. Mức đọc
**Partial.**
- Đọc full: §1–3, §4.4–4.5, §5–7.
- Đọc lướt: Result 1–2, Algorithm 1–4 (các công thức ma trận khối chi tiết).
- Không đọc: supplementary material.

## 3. Câu hỏi nghiên cứu
Làm sao suy luận variational nhanh, tận dụng tính thưa của ma trận, cho mô hình mixed model có **hai nhóm random effect chéo nhau** (crossed)? Ví dụ: học sinh × bài kiểm tra. Khi cả hai chiều đều lớn, hệ bình phương tối thiểu không còn thưa.

## 4. Mô hình & thuật toán
Mô hình:
$$y_{ii'}\mid\beta,u_i,u'_{i'},\sigma^2 \sim N(X_{ii'}\beta + Z_{ii'}u_i + Z'_{ii'}u'_{i'},\ \sigma^2 I),\quad u_i\sim N(0,\Sigma),\quad u'_{i'}\sim N(0,\Sigma').$$
Ký hiệu số nhóm là $m \ge m'$.

Prior cho các tham số phương sai có hai lựa chọn:
- (A) Inverse-Wishart / Inverse-$\chi^2$;
- (B) prior marginally non-informative của Huang & Wand (2013), dùng phân phối Inverse G-Wishart.

Ba mức ràng buộc dạng tích (product restriction):
- **I:** $q(\beta)\,q(u)\,q(u')$. Đơn giản nhất nhưng posterior quá hẹp.
- **II:** $q(\beta,u)\,q(u')$. Giữ tương quan giữa $\beta$ và chiều lớn hơn.
- **III:** $q(\beta,u,u')$. Chính xác nhất. Chỉ thưa khi $m'$ vừa phải.

Các cập nhật của $q(\beta,u_{all})$ được đưa về **bài toán bình phương tối thiểu thưa hai mức** (two-level sparse least squares, Nolan & Wand 2020) và giải bằng `SolveTwoLevelSparseLeastSquares`. Các cập nhật cho $\sigma^2,\Sigma,\Sigma'$ là chuẩn, theo Algorithm 4.

## 5. Giả định
- Response Gaussian.
- Hai cơ chế nhóm chéo nhau.
- Mean-field giữa nhóm hệ số và nhóm tham số covariance. Phần này rất chính xác nhờ tính trực giao (orthogonality), theo Menictas & Wand (2013).

## 6. Kết quả
**Mô phỏng:** $m=100$, $m'=20$, $n_{ii'}=10$, 100 lần lặp. Độ chính xác được đo bằng $100\{1-\tfrac12\int|q-p|\}$%:
- Ràng buộc III thường đạt ≥ 92%.
- Ràng buộc I kém rõ rệt với $\beta$ và $u$.
- Ràng buộc II ở giữa, nhưng kém cho $u'$.

**Tốc độ** (Fortran 77, 100 vòng lặp):

| $(m, m')$ | MFVB-II | MFVB-III |
|---|---|---|
| (100, 20) | 0.27 s | 4.9 s |
| (800, 160) | 55 s | 21,300 s (~6 giờ) |

- rstan chậm hơn MFVB-III 50–400 lần và không chạy được với cỡ lớn nhất.
- Gibbs khối thông thường trộn rất kém: autocorrelation tới 0.99, ESS chỉ khoảng 5.

**Dữ liệu thật:** NELS:88, 8,442 học sinh × 24 bài kiểm tra. MFVB-III chạy dưới 5 phút.

**Kết luận của tác giả:** bỏ ràng buộc I. Dùng III cho bài toán vừa, II cho bài toán rất lớn.

## 7. Hạn chế
- Chỉ xét response Gaussian.
- Chỉ xử lý batch, không có online.
- Ràng buộc III có chi phí tăng bậc hai.
- Không có code công khai. Code Fortran không được phát hành, theo những gì tôi tìm được.

## 8. Áp dụng cho trading/regime
Liên quan gián tiếp nhưng có ích cho mô hình **panel cổ phiếu**:
- $y_{it}$ là lợi suất (hoặc lợi suất vượt trội) của cổ phiếu $i$ ngày $t$.
- **Crossed effects** gồm hiệu ứng cổ phiếu $u_i$ (alpha, beta riêng) và hiệu ứng ngày/tuần $u'_t$ (cú sốc chung toàn thị trường). Đây đúng là cấu trúc "chéo".
- Với VN30 + ASX20 (khoảng 50 cổ phiếu) và khoảng 1,000 tuần thì $m'$ (số cổ phiếu) nhỏ, nên ràng buộc III khả thi.
- Có thể dùng để ước lượng **phân bố beta theo shrinkage** và so sánh mức độ "đồng biến" (co-movement) giữa hai thị trường. Thị trường mới nổi thường có hiệu ứng ngày lớn hơn, tức là co-movement cao hơn. Đây là giả thuyết cần kiểm tra.
- Muốn dùng cho regime thì cần thêm forgetting hoặc cho phương sai $\Sigma'$ thay đổi theo thời gian, vì phương sai cú sốc chung tăng mạnh trong khủng hoảng.
- Gợi ý: nếu Thanh làm Ý tưởng 4 (panel), dùng SMC hoặc MCMC thay cho VB, vì số chiều vừa phải.

## 9. Code
Supplementary material có trên trang JCGS (các suy dẫn và Algorithm S.2–S.3). Không có package.

## 10. Kiến thức tiên quyết
- Linear mixed model (random intercept/slope).
- Mean-field VB (Ormerod & Wand 2010).
- Phân rã QR và bình phương tối thiểu.
- Ma trận thưa.
- Inverse-Wishart.
