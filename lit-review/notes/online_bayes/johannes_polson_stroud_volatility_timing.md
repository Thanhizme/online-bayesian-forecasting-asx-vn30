# Johannes, Polson & Stroud — Sequential Optimal Portfolio Performance: Market and Volatility Timing

- **Trích dẫn:** Johannes, M., Polson, N. & Stroud, J. *Sequential Optimal Portfolio Performance: Market and Volatility Timing*. Working paper (bản nháp đầu 3/2000, bản này 2/2002). (Chưa xác minh bản đăng tạp chí — trích dẫn dưới dạng working paper.)
- **Link:** https://business.columbia.edu/sites/default/files-efs/pubfiles/563/seq_march.pdf — lưu tại `papers/online_bayes/johannes_polson_stroud_seq_portfolio_vol_timing.pdf`
- **Mức đọc:** đọc abstract, Introduction (kết quả chính), phần đặt bài toán; lướt phần còn lại.

## Ý tưởng chính
Đo **lợi ích kinh tế của khả năng dự báo** bằng **hiệu quả out-of-sample** của danh mục tối ưu tuần tự (không phải calibration ex-ante), với nhà đầu tư không biết tham số/trạng thái → phải lọc + học tham số (particle filter, tính estimation risk và parameter learning). Mô hình có expected return và volatility thay đổi theo thời gian; tách **market timing** (theo µ_t) và **volatility timing** (theo V_t).

## Kết quả
S&P 500 1980–2000: chiến lược **chỉ volatility timing thắng đồng đều** market timing, mô hình không dự báo và thị trường (CE và Sharpe). Risk aversion 4: Sharpe năm 0,71 (volatility timing) vs 0,49 (thị trường), 0,39 (không dự báo), 0,31 (expected-return timing); CE gain 3,26%/năm so với mô hình không dự báo. Market timing kém do **estimation risk** trong ước lượng/dự báo expected return.

## Hạn chế
Working paper; một chỉ số, một giai đoạn; phí giao dịch không rõ trong phần đã đọc.

## Áp dụng cho trading dữ liệu ngày VN/Úc
Bằng chứng ủng hộ thiết kế đề tài: **tín hiệu nên điều chỉnh exposure theo volatility/regime lọc online**, không cố dự báo dấu return. Baseline phải có: buy-and-hold, volatility targeting bằng EWMA/GARCH (không Bayes), để tách phần đóng góp của "Bayes online".

## Kiến thức tiên quyết
SV, particle filter, expected utility.

## Code
Không.
