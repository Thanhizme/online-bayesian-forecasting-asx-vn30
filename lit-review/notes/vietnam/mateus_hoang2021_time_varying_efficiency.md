# Mateus & Hoang (2021) — Frontier Markets, Liberalization and Informational Efficiency: Evidence from Vietnam

- **Trích dẫn**: Mateus, C., & Hoang, B. T. (2021). Frontier Markets, Liberalization and Informational Efficiency: Evidence from Vietnam. *Asia-Pacific Financial Markets*, 28(4), 499–526. https://doi.org/10.1007/s10690-021-09333-9
- **Link** (accepted manuscript, Aalborg Univ.): https://vbn.aau.dk/ws/files/475110105/35926_HOANG_Frontier_markets.pdf — file `papers/vietnam/hoang_aau_frontier_markets.pdf`
- **Mức đọc**: đọc kỹ data, method, findings, implications.
- **Peer review**: có.

## Câu hỏi
Hai đợt nới room ngoại (1/6/2009: 30%→49%; 1/9/2015: cho phép tới 100%) có làm thị trường hiệu quả hơn không? Chính sách nào khác tác động?

## Dữ liệu & giai đoạn
Giá đóng cửa ngày VN-Index và HNX-Index (Eikon), ~2005–9/2017.

## Phương pháp
Hurst exponent R/S; (i) so sánh mẫu con không chồng lấn 12–24 tháng trước/sau mốc; (ii) **Hurst rolling** cửa sổ 250, 370, 500 phiên; khung Adaptive Market Hypothesis; dánh dấu ~9 mốc chính sách (Luật CK 2006, giao dịch online, thay đổi T+ và biên độ 2012–2013, nới room 2015).

## Kết quả chính
- Đợt nới 2009: Hurst của cả hai chỉ số giảm về gần 0,5 → hiệu quả hơn (gắn với dòng vốn ngoại thực sự vào + giao dịch online).
- Đợt nới 2015: **không** cải thiện rõ (HNX không giảm, VN-Index không rõ) vì dòng vốn ngoại thực không tăng.
- Hurst của VN-Index gần 0,5 hơn HNX (HOSE hiệu quả hơn — blue-chip, nhiều NĐT ngoại).
- 2007 (bong bóng) và 2008 (khủng hoảng): Hurst tăng mạnh (long memory, herding cá nhân).
- **Hiệu quả thị trường thay đổi theo thời gian, không phải "có/không"**: có giai đoạn hiệu quả cao rồi quay lại kém hiệu quả.

## Hạn chế
R/S Hurst có bias mẫu nhỏ, nhạy với short memory/heteroskedasticity; không kiểm định ý nghĩa thống kê chặt cho đường rolling; không có chiến lược hay đánh giá out-of-sample.

## Liên quan dự án
- Là căn cứ học thuật mạnh cho giả thuyết **predictability là regime-dependent** ở VN (AMH) → đúng tinh thần mô hình tham số thay đổi theo thời gian/online Bayes.
- Gợi ý baseline: rolling-window estimator (250 phiên) — dự án có thể so sánh **SMC/online Bayes** với rolling Hurst/rolling AR(1) để đo hiệu quả theo thời gian, với uncertainty quantification (khoảng tin cậy posterior) — điều paper thiếu.
- Mốc chính sách = change points đã biết để validate.
