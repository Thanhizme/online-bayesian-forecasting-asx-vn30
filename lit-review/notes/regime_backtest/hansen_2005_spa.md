# Hansen (2005) — A Test for Superior Predictive Ability

- **Trích dẫn:** Hansen, P. R. (2005). A test for superior predictive ability. *Journal of Business & Economic Statistics*, 23(4), 365–380. DOI 10.1198/073500105000000063.
- **Link:** UNC Carolina Digital Repository (bản công khai) — `papers/regime_backtest/hansen_2005_spa.pdf`
- **Mức đọc:** đọc tóm tắt, giới thiệu, phần studentization & phân phối null phụ thuộc mẫu (lướt), ứng dụng lạm phát và kết luận.

## Ý chính
- Cùng khung với White (2000): m dự báo thay thế so với benchmark theo kỳ vọng loss; H0: benchmark không thua dự báo nào.
- Hai sửa đổi so với RC: (1) **thống kê studentized** t = max_k √n·d̄_k/ω̂_k — giảm ảnh hưởng của các dự báo thất thường; (2) **phân phối null phụ thuộc mẫu**: các mô hình rõ ràng kém (d̄_k rất âm) bị loại khỏi phân phối null bằng ngưỡng −√(2 log log n)·ω̂_k/√n → p-value "consistent" SPA_c; kèm cận dưới SPA_l và cận trên SPA_u (SPA_u ≈ RC studentized).
- Lý thuyết: **RC có thể bị "thao túng" bằng cách thêm mô hình kém/không liên quan** (power của RC → 0).
- Mô phỏng: studentization tăng power đáng kể (vd. từ ~15% lên ~53% trong một thiết lập).
- **Ứng dụng:** dự báo lạm phát Mỹ hằng năm; benchmark random walk. Khi mở rộng tập mô hình từ "nhỏ" sang "lớn", **p-value RC tăng từ 10.6% lên 96.3%**, còn SPA_c chỉ từ 4.8% lên 10% → hai kiểm định cho kết luận ngược nhau. Bài học: data mining quá mức có cái giá — giới hạn tập mô hình vào những gì có cơ sở lý thuyết.

## Hạn chế
- Khung dừng (stationary); **không xử lý so sánh mô hình có tham số ước lượng theo sơ đồ đệ quy** (tác giả nêu là hướng tương lai) → trong thực hành ta áp dụng trên chuỗi loss/lợi nhuận OOS đã sinh ra, coi như cho trước.
- Vẫn không hoàn toàn miễn nhiễm với nhiều mô hình kém.

## Áp dụng cho dự án
- **Kiểm định chính cho câu hỏi "chiến lược regime có thật sự tốt hơn baseline không?"**: benchmark = buy-and-hold hoặc trend-following; alternatives = mọi cấu hình đã thử (theo nhật ký). Loss = −(lợi suất ngày sau phí) hoặc −log predictive density. Báo cáo SPA_l, SPA_c, SPA_u.
- Kết hợp Model Confidence Set (Hansen, Lunde & Nason 2011 — chưa đọc) nếu muốn tập các mô hình tốt nhất.

## Code/package
Python `arch.bootstrap.SPA` (stationary bootstrap, trả về p-value lower/consistent/upper), `arch.bootstrap.MCS`.
