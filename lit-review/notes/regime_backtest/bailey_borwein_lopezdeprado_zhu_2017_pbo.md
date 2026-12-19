# Bailey, Borwein, López de Prado & Zhu (2017) — The Probability of Backtest Overfitting

- **Trích dẫn:** Bailey, D. H., Borwein, J. M., López de Prado, M. & Zhu, Q. J. (2017). The probability of backtest overfitting. *Journal of Computational Finance*, 20(4), 39–69. DOI 10.21314/JCF.2016.322. SSRN 2326253.
- **Link:** https://escholarship.org/uc/item/4w1110bb (PDF: `papers/regime_backtest/bailey_2016_pbo.pdf`, bản 02/2015, CC BY-NC)
- **Mức đọc:** đọc phần phương pháp (Mục 2.2 thuật toán CSCV, Mục 3 các thống kê overfit, Mục 4 chọn tham số S, Mục 5 hạn chế); chưa đọc chi tiết các ví dụ mô phỏng (Mục 6).

## Ý chính
- **PBO** = xác suất cấu hình được chọn tối ưu **in-sample** lại cho kết quả **dưới median** của N cấu hình **out-of-sample**.
- Phê phán **hold-out đơn**: (i) không tính số lần thử; (ii) hold-out thường đã bị "nhìn" khi thiết kế; (iii) phương sai cao với mẫu nhỏ — chọn hold-out "xui" có thể bác bỏ chiến lược đúng.
- **CSCV (combinatorially symmetric cross-validation):**
  1. Ma trận M (T × N): mỗi cột là chuỗi P&L của một cấu hình đã thử (cùng mốc thời gian).
  2. Chia hàng thành S khối liên tiếp bằng nhau (S chẵn).
  3. Với mọi tổ hợp S/2 khối (C(S, S/2) tổ hợp; S = 16 → C(16,8) = 12,870 — bài in "12,780", có lẽ lỗi đánh máy): ghép làm train J, phần bù làm test J̄.
  4. Chọn n* tốt nhất trên J (vd. theo Sharpe); tính hạng tương đối OOS ω̄_c = r̄_{n*}/(N+1); logit λ_c = ln(ω̄_c/(1−ω̄_c)).
  5. **PBO = tỉ lệ λ_c ≤ 0** (= ∫_{−∞}^0 f(λ)dλ).
- Thống kê đi kèm: **performance degradation** (hồi quy SR OOS lên SR IS của cấu hình tốt nhất — hệ số thường âm khi overfit), **probability of loss** (Prob[SR OOS của n* < 0]), **stochastic dominance** (quy trình chọn có tốt hơn chọn ngẫu nhiên không).
- Gợi ý: bác bỏ nếu PBO > 0.05 (theo khung Neyman–Pearson); PBO có thể làm prior trong ứng dụng Bayes.
- Chọn S: S = 16 cho ~12.9k logit, sai số ước lượng f(λ) < 0.01 (95%); với 4 năm dữ liệu ngày, S = 16 ↔ khối theo quý, giữ cấu trúc tự tương quan. N phải đủ lớn (N >> 10) để hạng tương đối đủ "mịn". T nên gấp đôi số quan sát dùng khi chọn mô hình (vì mỗi nửa chỉ T/2).

## Hạn chế (tác giả nêu, Mục 5)
- Đối xứng hoá có thể không phù hợp khi thước đo hiệu quả có **tự tương quan mạnh**; không phải cách duy nhất (K-fold CV có thể hợp hơn).
- Cần **báo cáo đầy đủ mọi lần thử** (file-drawer problem); với guided search, mỗi cột là kết quả cuối của một lần tìm kiếm, không phải bước trung gian; không thêm cấu hình "chắc chắn hỏng" để làm đẹp kết quả.
- **Không kiểm tra tính đúng của backtest**: nếu phí sai hoặc có look-ahead, PBO vẫn sai.
- Chỉ phản ánh structural break **trong** mẫu; nếu cả mẫu thuộc một regime, PBO không cảnh báo được.
- PBO cao không có nghĩa không có chiến lược tốt (nhiều cấu hình đều tốt như nhau → PBO cao).
- Ghi chú của tôi: CSCV cho phép train trên khối **sau** và test trên khối **trước** → không tôn trọng thứ tự thời gian; với chiến lược regime có cửa sổ ước lượng dài, mỗi cột P&L phải được tạo bằng walk-forward trước, CSCV chỉ dùng để đánh giá **quy trình chọn cấu hình**.

## Áp dụng cho dự án
- Mỗi thị trường: lưu ma trận P&L ngày (OOS walk-forward) của **mọi** cấu hình đã thử (vd. lưới λ jump model × features × phí) → tính PBO với S = 8–16 (VN dữ liệu ngắn → S nhỏ hơn).
- Báo cáo PBO cùng DSR (hai góc nhìn: DSR = ý nghĩa của chiến lược được chọn; PBO = độ tin cậy của quy trình chọn).

## Kiến thức tiên quyết
Cross-validation, thống kê thứ hạng, logit.

## Code/package
`pypbo` (Python, GitHub — chưa kiểm tra tình trạng); R `pbo` (CRAN); dễ tự cài đặt (vài chục dòng).
