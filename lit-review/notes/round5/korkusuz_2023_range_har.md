# Korkusuz, Kambouroudis & McMillan (2023) — Range estimators trong HAR-RV-X (G7)

- **Trích dẫn:** Korkusuz, B., Kambouroudis, D. & McMillan, D. G. (2023). Do extreme range estimators improve realized volatility forecasts? Evidence from G7 stock markets. *Finance Research Letters* 55 (Part B), 103992. DOI 10.1016/j.frl.2023.103992. (Tập 55 Part B lấy từ mã IDEAS `v55y2023ipbs1544612323003641`; chưa đối chiếu trang nhà xuất bản.)
- **File:** `papers/round5/korkusuz_thesis_stirling.pdf` — **luận án PhD** của B. Korkusuz (Univ. of Stirling, 1/2023), **Chương 3** là "phiên bản dài hơn" của bài FRL (chú thích 8 của luận án). Bản accepted của bài FRL trên STORRE bị embargo đến 9/5/2024 nhưng phiên này không thử tải.
- **Mức đọc:** đọc toàn văn **Chương 3** (≈ tr. 59–85). Bảng kết quả (Table 4) bị vỡ khi trích văn bản, nên kết quả chỉ lấy từ **lời văn** của tác giả, không có số loss cụ thể. Bản FRL có thể khác chương luận án.

## Thiết kế
- Dữ liệu: Oxford-Man Realized Library, 7 chỉ số G7 (CAC, DAX, FTSE, FTSE MIB, Nikkei, S&P/TSX, S&P 500), 1/6/2009–22/10/2021, sau đồng bộ ngày ≈ 2.780 quan sát; 600 ngày in-sample, **2.180 ngày OOS** (19/1/2012–22/10/2021), rolling 600 ngày (recursive làm robustness).
- **Target = RV 5 phút** (không phải range). Mô hình HAR-RV-X: HAR-RV + **một** biến X trong {qua đêm (ONV), close-to-close (CC), Parkinson (PK), Garman–Klass (GK), Rogers–Satchell (RS), Yang–Zhang (YZ)}, cộng tổ hợp dự báo (COMB). Thêm "model-free": dùng chính estimator range làm dự báo RV.
- Đánh giá: QLIKE, **HMSE**, $R^2$ Mincer–Zarnowitz; MCS (Hansen et al. 2011).

## Kết quả (theo lời văn)
- **Kết luận chung: "inconclusive"**, phụ thuộc chỉ số và loss.
  - CAC, DAX: chỉ **ONV (qua đêm)** cải thiện HAR-RV; range không thêm thông tin; tổ hợp có ích.
  - FTSE: PK tốt nhất. FTSE MIB: ONV hứa hẹn. Nikkei: CC tốt nhất theo mọi loss. S&P/TSX: PK theo QLIKE/HMSE. S&P 500: **QLIKE và HMSE mâu thuẫn** (QLIKE chọn COMB/GK, HMSE và MZ chọn PK).
  - **Estimator đơn giản (PK, GK) có ích hơn estimator phức tạp (RS, YZ)** — RS, YZ "hầu như không chứa thông tin mới".
  - "Model-free" (range của chính nó làm dự báo) được báo cáo **vượt trội** HAR-RV-X. Văn bản không nói rõ range ngày nào dự báo RV ngày nào — **cần kiểm tra khả năng look-ahead** trước khi dùng kết quả này.
- In-sample: PK cải thiện $\bar R^2$ ở 5/7 chỉ số.

## Nhận xét phương pháp
- Tác giả gọi HMSE là "robust" theo Patton (2011), nhưng HMSE $= (1 - \hat\sigma^2/h)^2$ chính là **MSE-prop** mà Patton chứng minh **không robust** (dự báo tối ưu chệch lên). Mâu thuẫn QLIKE–HMSE trên S&P 500 có thể chính là do điều này. Chỉ tin phần kết luận dựa trên QLIKE.
- Một biến X mỗi lần; không có hệ số thay đổi theo thời gian; không dự báo mật độ.

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **Bằng chứng gián tiếp:** bài **không** trả lời câu hỏi "HAR chỉ dùng range khi không có intraday" (target vẫn là RV 5 phút). R3 tóm tắt bài này như bằng chứng cho proxy range — cần **diễn đạt lại**: bài cho thấy PK/GK và ONV mang thông tin dự báo **cho RV**, không phải range-HAR là tốt.
2. **Thiết kế:** giữ đề xuất R3: biến giải thích gồm GK (hoặc PK) phiên + **thành phần qua đêm riêng** (ONV là biến có ích ổn định nhất ở CAC/DAX/FTSE MIB). Đặt ONV thành **một hồi quy riêng** thay vì cộng gộp vào proxy, để mô hình tự chọn trọng số. YZ chỉ làm robustness, như R3 đã nói.
3. **Đánh giá:** dùng QLIKE (+ log score), không dùng HMSE (xem note Patton).
4. **Baseline nên thêm:** "random walk range" (dự báo phương sai ngày mai = GK hôm nay, có chuẩn hóa) — baseline rẻ mà bài cho là mạnh. Bắt buộc căn ngày đúng (range ngày t dự báo ngày t+1).
5. AU-A: với STW (ETF), ONV đo được từ open ETF; ^AXJO thì không (open = close hôm trước, R2). VN-A: ONV của VN30 phụ thuộc chất lượng giá ATO (đã nêu trong PROPOSALS). VN-B: không liên quan.
