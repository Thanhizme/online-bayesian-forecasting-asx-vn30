# Romano & Wolf (2005) — Stepwise Multiple Testing as Formalized Data Snooping

- **Trích dẫn:** Romano, J. P. & Wolf, M. (2005). Stepwise multiple testing as formalized data snooping. *Econometrica*, 73(4), 1237–1282. Bản đọc: UPF Economics Working Paper 712 (10/2003).
- **Link:** https://econ-papers.upf.edu/papers/712.pdf (PDF: `papers/regime_backtest/romano_wolf_2005.pdf`)
- **Mức đọc:** đọc abstract, giới thiệu, định nghĩa FWE (Mục 2–3); chưa đọc chứng minh, mô phỏng và ứng dụng thực (Mục 8).

## Ý chính
- RC của White chỉ trả lời "có chiến lược nào thắng benchmark không". Romano–Wolf đặt K giả thuyết H_{0,k}: θ_k ≤ 0 (chiến lược k không thắng benchmark) và hỏi **những chiến lược nào** thực sự thắng.
- Kiểm soát **familywise error rate (FWE)** — xác suất bác bỏ sai ít nhất một giả thuyết đúng — theo nghĩa mạnh (strong control), tiệm cận.
- **StepM (step-down):** bước 1 giống RC (bootstrap phân phối của max thống kê); bác bỏ những giả thuyết vượt ngưỡng; bước sau loại các giả thuyết đã bác bỏ và tính lại ngưỡng trên tập còn lại → power cao hơn single-step mà vẫn kiểm soát FWE. Dùng bootstrap nên **tự động nắm được cấu trúc phụ thuộc** giữa các chiến lược (khác Bonferroni/Holm). Khuyến nghị **studentization**.
- Phân biệt FWE (khắt khe) với FDR (tỉ lệ phát hiện sai, ít khắt khe hơn — Benjamini–Hochberg).
- Ví dụ động cơ: quỹ tương hỗ vs S&P 500 — "có quỹ nào thắng?" (RC) vs "quỹ nào thắng?" (StepM).

## Áp dụng cho dự án
- Khi so nhiều phương pháp regime (HMM, JM, MS-GARCH, Bayes HMM, WK-means…) với cùng benchmark trên VN và Úc: StepM cho biết phương pháp nào thắng có ý nghĩa sau hiệu chỉnh đa kiểm định.

## Code/package
Python `arch.bootstrap.StepM`.
