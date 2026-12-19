# Arnott, Harvey & Markowitz (2019) — A Backtesting Protocol in the Era of Machine Learning

- **Trích dẫn:** Arnott, R., Harvey, C. R. & Markowitz, H. (2019). A backtesting protocol in the era of machine learning. *Journal of Financial Data Science*, 1(1), 64–74. DOI 10.3905/jfds.2019.1.064. SSRN 3275654.
- **Link:** https://papers.ssrn.com/abstract=3275654 (PDF bản WP 29/10/2018, bản sao bên thứ ba: `papers/regime_backtest/arnott_harvey_markowitz_2019.pdf` — có thể khác chút với bản đăng)
- **Mức đọc:** đọc phần mở đầu (ví dụ "alpha-bet") và toàn bộ Exhibit 2 (giao thức 7 điểm); lướt phần thảo luận từng điểm.

## Ý chính
- Ví dụ "alpha-bet": chiến lược long–short theo **chữ cái của mã cổ phiếu** (S(3)–U(3)) trên NYSE 1963–1988, "được xác nhận" OOS 1989–2015, alpha ~6%/năm, turnover < 10%/năm, không tương quan với factor nào, lãi ~50% trong khủng hoảng — hoàn toàn là sản phẩm data mining. Bài học: (1) **một lần chia train/test theo thời gian không bảo vệ** khỏi chọn lọc trên lịch sử duy nhất; (2) dữ liệu tài chính rất ít (~700 quan sát tháng) so với nhu cầu của ML; (3) cần prior kinh tế mạnh.
- **Giao thức 7 điểm (Exhibit 2):**
  1. *Động cơ nghiên cứu*: có nền tảng kinh tế; giả thuyết có **trước** khi nghiên cứu.
  2. *Multiple testing*: ghi lại **mọi** mô hình/biến đã thử (thành công và thất bại); tính mọi biến tương tác; không dừng ngay khi thấy mô hình tốt.
  3. *Dữ liệu & mẫu*: dữ liệu hợp lý, kiểm tra tính toàn vẹn; biến đổi dữ liệu (scaling) **chọn trước** và bền với thay đổi nhỏ; quy tắc loại outlier/winsorize chọn trước, chỉ thử **một** quy tắc.
  4. *Cross-validation*: OOS thật chỉ có khi giao dịch live; ngăn "lặp OOS" (sửa mô hình sau khi xem OOS); OOS phải đại diện cho thực tế (phí, dữ liệu được sửa đổi).
  5. *Động lực mô hình*: bền với thay đổi cấu trúc; tính rủi ro đông đúc (crowding); hạn chế chỉnh mô hình live.
  6. *Độ phức tạp*: tránh curse of dimensionality; mô hình đơn giản nhất khả thi; diễn giải được.
  7. *Văn hoá nghiên cứu*: thưởng chất lượng khoa học, không thưởng "tìm ra chiến lược thắng"; chấp nhận phần lớn kiểm định thất bại.

## Áp dụng cho dự án
- Dùng làm **checklist tự đánh giá** trong báo cáo (một bảng 7 dòng: dự án đáp ứng thế nào).
- Điểm 4b đặc biệt quan trọng: khoá giai đoạn holdout cuối (vd. 2024–2026) và chỉ chạy **một lần** khi đã cố định mọi thiết kế.

## Kiến thức tiên quyết
Không có — đọc nhanh.
