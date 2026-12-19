# Patton (2011) — So sánh dự báo volatility với proxy không hoàn hảo

- **Trích dẫn:** Patton, A. J. (2011). Volatility forecast comparison using imperfect volatility proxies. *Journal of Econometrics* 160(1), 246–256. DOI 10.1016/j.jeconom.2010.03.034.
- **File:** `papers/round5/patton_2011_qfr175.pdf` — UTS Quantitative Finance Research Centre, Research Paper 175 (4/2006; "first version 3/2004"). **Là bản working paper 2006**, không phải bản đăng 2011; ký hiệu và số thứ tự mệnh đề có thể khác bản tạp chí.
- **Mức đọc:** đọc toàn văn §1–3 và §5; §4 (ứng dụng IBM) đọc phần mô tả và chú thích bảng; lướt phụ lục chứng minh.

## Nội dung chính
- **Định nghĩa "robust":** hàm loss L là robust nếu thứ hạng của hai dự báo theo kỳ vọng loss là như nhau dù dùng phương sai có điều kiện thật $\sigma_t^2$ hay một **proxy không chệch có điều kiện** $\hat\sigma^2_t$ ($E_{t-1}[\hat\sigma^2_t] = \sigma^2_t$).
- **Điều kiện cần:** dự báo tối ưu theo L phải là $\sigma^2_t$. Trong 9 loss phổ biến (MSE, QLIKE, MSE-LOG, MSE-SD, MSE-prop, MAE, MAE-LOG, MAE-SD, MAE-prop) **chỉ MSE và QLIKE** thỏa.
- **Mức méo khi dùng $r_t^2$ làm proxy (Gauss):** MAE chọn dự báo tối ưu ≈ 0,45σ²; MSE-SD chọn $(2/\pi)\sigma^2 \approx 0{,}64\sigma^2$; dải dự báo tối ưu theo các loss không robust trải từ ~¼ đến ~3 lần σ² (Table 1). Ví dụ GARCH(1,1) α = 0,05, β = 0,9: DM với MSE-SD bác bỏ dự báo **đúng** để chọn dự báo 0,64σ² khi n > 145 ngày.
- **Range làm proxy:** $E[RG^2] = 4\log 2\cdot\sigma^2 \approx 2{,}7726\sigma^2$; range điều chỉnh $RG^* = RG/(2\sqrt{\log 2}) \approx 0{,}6006\,RG$ có $RG^{*2}$ không chệch; $MSE(RG^{*2}) \approx 0{,}4073\sigma^4$ ≈ 1/5 MSE của $r_t^2$ — **tương đương RV từ khoảng 5 quan sát trong ngày**. Với loss không robust, méo do range ≈ RV từ 4–6 quan sát (MSE-SD: 0,918σ²; MAE: 0,827σ²). (Giả định: Brownian, không drift, không nhảy, volatility hằng trong ngày.)
- **Proposition 1:** dấu của đạo hàm bậc ba $\partial^3 L/\partial(\sigma^2)^2\partial h$ quyết định dự báo tối ưu chệch lên hay xuống; MSE-LOG và MSE-SD chệch xuống, MSE-prop chệch lên.
- **Proposition 2–3:** L robust ⟺ $L(\hat\sigma^2,h) = \tilde C(h) - \tilde C(\hat\sigma^2) + B(\hat\sigma^2) + C(h)(\hat\sigma^2 - h)$ (dạng Bregman), C giảm ngặt. **MSE là loss robust duy nhất chỉ phụ thuộc sai số $\hat\sigma^2 - h$; QLIKE là loss robust duy nhất chỉ phụ thuộc tỷ số $\hat\sigma^2/h$.**
- **Proposition 4:** họ robust thuần nhất tham số b, gồm MSE (b = 0) và QLIKE (b = −2): $L = \hat\sigma^2/h - \log(\hat\sigma^2/h) - 1$ khi b = −2. b < 0 phạt dự báo thấp nặng hơn.
- Lưu ý: robust **về thứ hạng**, không phải về mức loss (mức loss vẫn bị thổi lên do nhiễu proxy). Điều kiện moment cho DMW được nêu (Proposition 5).
- Ứng dụng IBM (TAQ, 1993–2003): so 60-day rolling window với RiskMetrics (λ = 0,94) bằng MZ và DMW với 4 proxy; chỉ minh họa.

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **Lỗi tiềm ẩn trong thiết kế hiện tại:** AU-A mô hình hóa $v_t = \log(\text{proxy})$ và dễ bị cám dỗ đánh giá bằng **MSE trên log** (MSE-LOG) hoặc $R^2$ của hồi quy log — cả hai **không robust** (Patton; Hansen–Lunde 2006). Phải chuyển dự báo log-variance về **dự báo phương sai** (hiệu chỉnh Jensen như Bekierman–Manner/Buccheri–Corsi) rồi chấm bằng **QLIKE** (và MSE phụ). PREREG phải ghi rõ.
2. **Proxy phải không chệch có điều kiện cho phương sai:** dùng $RG^{*2} = RG^2/(4\log 2)$ (Parkinson) hoặc GK (có hệ số chuẩn hóa), **cộng phần qua đêm** $(\log O_t/C_{t-1})^2$ như R3 khuyến nghị; **không** dùng $\log(r^2+c)$ hay log range làm proxy **để chấm điểm**. $\log(r^2+c)$ chỉ dùng làm biến giải thích hoặc robustness của mô hình, không làm thước đo.
3. **Độ nhiễu của proxy range:** tương đương RV ~5 quan sát/ngày → sức phân biệt của QLIKE/DM thấp hơn nhiều so với các bài HAR dùng RV 5 phút (Bekierman–Manner; Buccheri–Corsi). Đây là lý do thêm để **primary endpoint là log score của lợi suất** (quan sát chính xác) như PROPOSALS đã chọn; QLIKE trên proxy là secondary.
4. Có thể báo cáo thêm họ loss Patton với b ∈ {0, −1, −2} như phân tích độ nhạy (rẻ).
5. VN-A: range ở cấp cổ phiếu VN bị cắt bởi biên độ → $RG^{*2}$ **chệch xuống** trong ngày chạm biên; ở cấp chỉ số ít hơn. Ghi giả định này; VN-B là nơi xử lý đúng. VN-B: dùng QLIKE khi so volatility lọc từ SV giá ẩn với SV bỏ qua censoring trên dữ liệu thật (không có σ thật).
