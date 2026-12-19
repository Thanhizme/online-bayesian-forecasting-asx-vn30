# Harvey, Liu & Zhu (2016) — …and the Cross-Section of Expected Returns

- **Trích dẫn:** Harvey, C. R., Liu, Y. & Zhu, H. (2016). …and the cross-section of expected returns. *Review of Financial Studies*, 29(1), 5–68. NBER WP 20592 (10/2014).
- **Link:** https://www.nber.org/papers/w20592 (PDF: `papers/regime_backtest/harvey_liu_zhu_2016.pdf`)
- **Mức đọc:** đọc tóm tắt, giới thiệu, Mục khung multiple testing (định nghĩa FWER/FDR, Bonferroni, Holm, BHY); chưa đọc phần mô hình ước lượng ngưỡng có tương quan và phụ lục danh mục 316 factor.

## Ý chính
- Sau hàng trăm bài báo đề xuất **316 factor** (bộ sưu tập của tác giả — có lẽ còn thiếu), dùng ngưỡng t > 2.0 cho factor mới là **không hợp lý** về thống kê lẫn kinh tế.
- Khung multiple testing: phân biệt **FWER** (xác suất có ít nhất một phát hiện sai — Bonferroni, Holm) và **FDR** (tỉ lệ kỳ vọng phát hiện sai trong các phát hiện — Benjamini–Hochberg–Yekutieli, BHY, cho phép phụ thuộc tuỳ ý).
- Đưa ra chuỗi ngưỡng t lịch sử từ 1967 đến nay (ngưỡng tăng theo số factor đã kiểm định) và một phương pháp mới cho phép tương quan giữa các kiểm định và dữ liệu thiếu.
- **Kết luận:** factor mới cần **t > 3.0**; "phần lớn các phát hiện được công bố trong kinh tế tài chính có lẽ là sai" (tương tự Ioannidis trong y học).

## Áp dụng cho dự án
- Khi báo cáo alpha/hiệu quả của chiến lược regime: báo cáo t-stat (HAC) và so với ngưỡng 3.0 chứ không chỉ 2.0; khi so nhiều chiến lược/tài sản, dùng Holm (FWER) hoặc BHY (FDR) cho p-value.
- Bổ sung cho DSR (Bailey & López de Prado 2014 trích HL như ngưỡng thay thế cho E[max SR]).

## Hạn chế
Bối cảnh cross-section factor (Mỹ); ngưỡng 3.0 là cho "cộng đồng" nghiên cứu, không trực tiếp là số lần thử của một dự án.

## Code/package
`statsmodels.stats.multitest.multipletests` (method="holm", "fdr_bh", "fdr_by").
