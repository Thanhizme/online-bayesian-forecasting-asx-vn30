# Buccheri & Corsi (2021) — HARK the SHARK

- **Trích dẫn:** Buccheri, G. & Corsi, F. (2021). HARK the SHARK: Realized volatility modeling with measurement errors and nonlinear dependencies. *Journal of Financial Econometrics* 19(4), 614–649. DOI 10.1093/jjfinec/nbz025. SSRN 3089929.
- **File:** `papers/round5/buccheri_corsi_2021_wp2019.pdf` — accepted version (4/2019) trên City Research Online (openaccess.city.ac.uk/id/eprint/23156). Online appendix (công thức score, Kalman có tham số thay đổi, mô phỏng) **chưa tải, chưa đọc** (có trên art.torvergata.it).
- **Mức đọc:** **đọc toàn văn** phần chính (§1–4) qua trích xuất văn bản; bảng số đọc từ text (căn cột phải suy ra theo thứ tự cột trong chú thích bảng, có thể lệch ở vài ô — các số dưới đây đã đối chiếu với lời văn).

## Mô hình
- HAR **không chồng lấn**: $RV_{t+1} = \beta_0 + \beta_1 RV_t + \beta_2 RV_{t-1|t-4} + \beta_3 RV_{t-5|t-21} + \eta_{t+1}$ (8) — giống đặc tả AU-A (R1 M7).
- Sai số đo: $\log RV_t = \log IV_t + \xi_t$, $\xi_t\sim MN(0, 2\Delta IQ_t/IV_t^2)$ (6); ước lượng $V_t = \tfrac{2}{3}\sum r^4/(\sum r^2)^2$ (7).
- **HARK** (14–17): HAR viết thành state-space tuyến tính 22 chiều (trạng thái = IV trễ 0..21), phương trình đo $RV_t = Z\alpha_t + \epsilon_t$, $\epsilon_t\sim N(0,h_t)$ với $h_t$ **lấy từ realized quarticity** (không ước lượng). Kalman + MLE. Kalman gain nhỏ khi RV đo kém.
- **SHAR** (21–26): HARlog với **mọi** hệ số và log phương sai sai số thay đổi theo **score-driven** (GAS, Creal–Koopman–Lucas 2013): $f_t = (\beta_{0,t},\beta_{1,t},\beta_{2,t},\beta_{3,t},\log q_t)$, $f_{t+1} = \omega + A s_t + B f_t$, $s_t = I_{t|t-1}^{-1}\nabla_t$. Thực nghiệm dùng dạng tối giản **$f_{t+1} = f_t + A s_t$** với A chéo 5×5 (39) (random walk kiểu score, chỉ 5 tham số tĩnh). Nhận Bekierman–Manner (2018) là **trường hợp riêng lồng trong SHAR**.
- **SHARK** (27–34): HARK với tham số thay đổi theo score, lọc hợp nhất Kalman + score (Delle Monache et al. 2016).
- Dự báo một bước có hiệu chỉnh Jensen: $E_t[\exp(RV^l_{t+1})] = \exp(\mu_{t+1} + q_{t+1}/2)$ (bản WP in $q^2/2$ ở (35),(37) — có vẻ là lỗi đánh máy hoặc ký hiệu; cần kiểm bản JFEC); với HARK $\exp(Za_{t+1} + ZP_{t+1}Z'/2)$ (36). Đa bước: dạng đóng cho HARlog/HARK (Prop. 1–2), mô phỏng cho SHAR/SHARK.

## Dữ liệu và thiết kế
- S&P 500 futures, 3/1/1995–21/6/2013 (4.259 ngày); 18 cổ phiếu NYSE 2006–2014 (2.250 ngày). RV từ M = 39, 78, 390 (10, 5, 1 phút).
- OOS: S&P dự báo 2.259 ngày cuối (12/2002–6/2013), chia hai giai đoạn (trước/sau 9/2008); NYSE: năm 2014 (250 ngày). Cửa sổ **rolling 2.000 ngày** hoặc static. Loss MSE, QLIKE (theo Patton 2011); MCS 90%; kiểm định đa horizon Quaedvlieg (2019).

## Kết quả (số liệu)
- Bias sửa được: M = 39, $\beta_1$ HARK = 0,5420 ± 0,0153 so với HARlog 0,4167 ± 0,0158.
- NYSE, M = 78, rolling, QLIKE tương đối so với HAR (Table 5): HARQ 1,263; **HARlog 0,707**; HARK 0,701; SHAR 0,693; **SHARK 0,687**; ARFIMA 0,702; HARST 0,709. (Mức chênh lớn HAR → HARlog là do cửa sổ ước lượng chứa 2008; mô hình log ít bị ảnh hưởng.)
- Tác giả tổng kết: gain do **tham số thay đổi theo thời gian ≈ 2%** loss (φ_tvp), có ý nghĩa thống kê, không phụ thuộc tần suất lấy mẫu, tăng nhẹ theo horizon; gain do **dị phương sai** (HAR → HARlog) là lớn nhất, nhất là giai đoạn biến động; gain do **sai số đo** "relevant at small and intermediate sampling frequencies" và tiến về 1 khi M tăng (bảng và lời văn cho thấy lớn nhất ở M = 39, tức 10 phút; ngoặc đơn trong phần kết luận bản WP ghi "(1minute)… (5-minute)", mâu thuẫn với bảng — cần kiểm bản JFEC).
- SHAR/SHARK ước lượng trên **cửa sổ tĩnh** vẫn ngang/hơn mô hình hệ số hằng ước lượng trên cửa sổ trượt (Table 6) → tham số thay đổi tự thích nghi thay cho re-estimation.
- Kiểm định multi-horizon (Quaedvlieg 2019): bác bỏ ở 5% cho HARlog − SHAR (MSE).

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **Novelty thu hẹp:** "HAR log với mọi hệ số + phương sai sai số thay đổi theo thời gian, cập nhật online, dự báo một bước" **đã có** dưới dạng score-driven (SHAR). Đây là đối thủ tần suất trực tiếp nhất của AU-A: SHAR với $f_{t+1}=f_t + A s_t$ là một bộ lọc "forgetting ngầm" cho cả hệ số và σ². AU-A không thể nói "lần đầu cho hệ số HAR trôi theo thời gian".
2. **Độ lớn hiệu ứng kỳ vọng:** ~2% QLIKE từ TVP trên RV chất lượng cao. Với proxy range ngày nhiễu hơn, phải tính MDE trước. Phần lợi lớn nhất (HAR → log-HAR) AU-A **đã có sẵn** do dùng log proxy, nên đừng gán lợi ích đó cho forgetting: luôn so forgetting với **HARlog** chứ không với HAR mức.
3. **Baseline nên thêm:**
   - **SHAR** (GAS, 5 tham số tĩnh, $f_{t+1} = f_t + A s_t$). Score và information của hồi quy Gauss có dạng đóng; cài trong NumPy được. Đây là "GAS" đúng nghĩa cho AU-A (PROPOSALS đang ghi "GAS-t" như một baseline volatility lợi suất; nên tách: GAS-t cho lợi suất, SHAR cho proxy).
   - **HARK-range:** ý tưởng dùng phương sai sai số đo đã biết theo từng ngày áp được cho proxy range: GK/Parkinson có phương sai sai số xấp xỉ biết được (Molnár 2012), nên có thể cho $h_t$ tỷ lệ với bình phương proxy. Đây là một biến thể **mới và rẻ** cho tầng (a): DLM với phương sai đo thay đổi theo ngày. Ghi như mở rộng tùy chọn, không bắt buộc cho MVP.
4. **Thiết kế:** dùng cùng hiệu chỉnh Jensen khi chuyển log-variance → variance cho mọi mô hình; báo cáo cả QLIKE điểm (để so với literature HAR) và log score mật độ lợi suất (primary).
5. **VN-A:** chưa thấy HAR/SHAR cho VN; cùng nhận xét về độ lớn hiệu ứng. VN-B: không liên quan.
