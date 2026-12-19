# Cuong & Chau (2021) — The dynamic interrelation of VN-Index and major world stock markets: Bayesian DCC-GARCH approach

- **Trích dẫn**: Dong, M. C., & Tran, M. C. (2021). The dynamic interrelation of VN-Index and major world stock markets: Bayesian DCC-GARCH approach. *TNU Journal of Science and Technology*, 226(09), 30–37. https://doi.org/10.34238/tnu-jst.4365
- **Link**: https://jst.tnu.edu.vn/jst/article/download/4365/pdf — file `papers/vietnam/cuong_chau_2021_bayes_dccgarch_vn.pdf`
- **Mức đọc**: toàn bài (ngắn).

## Câu hỏi
Tương quan động giữa VN-Index và NYSE, Nikkei, Euronext thay đổi thế nào qua các chu kỳ?

## Dữ liệu
Lợi suất log ngày ×100, 7/2000–3/2021.

## Phương pháp
DCC-GARCH(1,1) với sai số Student-t đa biến, **ước lượng Bayes bằng MCMC** (10.000 vòng, burn-in 3.000; kiểm tra trace/ACF); so sánh EAIC/EBIC/DIC (DIC = 21.325,66).

## Kết quả chính
Tương quan VN–thế giới luôn dương; tăng mạnh trong 2008–2009 và COVID-19 (contagion). VN-Index có lợi suất trung bình cao nhất trong 4 thị trường.

## Hạn chế
- Dữ liệu ngày của các thị trường khác múi giờ (Mỹ đóng cửa sau VN) → tương quan cùng ngày bị đánh giá thấp, nên dùng return tuần hoặc lag Mỹ t−1; không đề cập căn chỉnh ngày nghỉ.
- MCMC **batch**, không online; priors không biện luận; không đánh giá dự báo out-of-sample.
- Tạp chí trong nước.

## Liên quan dự án
- **Gần như là paper Bayes duy nhất về VN-Index tìm được** → xác nhận khoảng trống: chưa có ứng dụng SMC/particle filter/online Bayes cho TTCK VN (theo tìm kiếm của tôi, 11/2026).
- Gợi ý biến ngoại sinh cho model regime: return S&P 500 ngày t−1 (đã biết trước khi VN mở cửa — không look-ahead) có thể là covariate trong mô hình state-space cho VN-Index.
