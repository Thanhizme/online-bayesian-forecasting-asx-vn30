# White (2000) — A Reality Check for Data Snooping

- **Trích dẫn:** White, H. (2000). A reality check for data snooping. *Econometrica*, 68(5), 1097–1126. DOI 10.1111/1468-0262.00152.
- **Link:** PDF từ trang khoá học UW–Madison (B. Hansen): `papers/regime_backtest/white_2000_rc.pdf`
- **Mức đọc:** đọc Mục 1 (giới thiệu), Mục 3 (cài đặt bootstrap), Mục 4 (ví dụ S&P 500), Mục 5 (kết luận); lướt lý thuyết Mục 2.

## Ý chính
- **Data snooping**: dùng cùng một bộ dữ liệu nhiều lần để suy luận/chọn mô hình → kết quả tốt có thể chỉ do may mắn. Gần như không tránh được với chuỗi thời gian tài chính (chỉ có một lịch sử). Ví dụ "newsletter scam".
- **Reality Check (RC):** kiểm định H0: *mô hình tốt nhất trong l mô hình đã thử không có khả năng dự báo vượt trội so với benchmark*. Thống kê V̄ = max_k √n · f̄_k với f_{k,t} = hiệu số hiệu quả (loss/lợi nhuận) giữa mô hình k và benchmark trên n quan sát dự báo.
- p-value bằng **stationary bootstrap** (Politis & Romano 1994): độ dài khối ngẫu nhiên với tham số q (vd. q = 0.1; q nhỏ hơn khi phụ thuộc mạnh; q = 1 nếu martingale difference); N = 500–1000 lần lặp. Chỉ ra cách làm **đệ quy**: thêm từng mô hình, cập nhật max → p-value theo tiến trình tìm kiếm.
- **Ví dụ:** dự báo hướng lợi suất ngày S&P 500 (1991–1994, n = 758) với C(29,3) = 3,654 mô hình hồi quy tuyến tính dùng chỉ báo kỹ thuật (momentum, trend, RSI, MA oscillator); benchmark = hằng số (EMH). Mô hình tốt nhất đúng hướng 54.75% vs 50.79%; **p-value naive = 0.0036 nhưng p-value Reality Check = 0.204** → không có bằng chứng sau khi tính data snooping.

## Hạn chế
- Bảo thủ; nhạy với việc thêm các mô hình kém/không liên quan (Hansen 2005 chỉ ra và sửa bằng SPA).
- Chỉ trả lời "có mô hình nào tốt hơn benchmark không", không chỉ ra những mô hình nào (Romano & Wolf 2005 sửa bằng StepM).
- Cần lưu chuỗi hiệu quả của **toàn bộ** mô hình đã thử.
- Có bằng sáng chế cho cài đặt máy tính (U.S. Patent 5,893,069 — tác giả ghi chú; chỉ ảnh hưởng thương mại).

## Áp dụng cho dự án
- Benchmark = buy-and-hold (hoặc trend-following đơn giản); "mô hình" = mọi cấu hình chiến lược regime đã thử; f_{k,t} = chênh lệch lợi suất ngày sau phí (hoặc chênh lệch log score cho dự báo). Dùng SPA (bản cải tiến) làm kiểm định chính, RC báo cáo kèm.

## Code/package
Python `arch` (`arch.bootstrap.SPA` cung cấp p-value lower/consistent/upper; `StepM`; `StationaryBootstrap`). R: `tseries`… (chưa kiểm tra).
