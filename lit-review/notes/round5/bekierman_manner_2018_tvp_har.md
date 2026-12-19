# Bekierman & Manner (2018) — HAR với hệ số thay đổi theo thời gian (state-space HAR)

- **Trích dẫn:** Bekierman, J. & Manner, H. (2018). Forecasting realized variance measures using time-varying coefficient models. *International Journal of Forecasting* 34(2), 276–287. DOI 10.1016/j.ijforecast.2017.12.005.
- **File:** `papers/round5/bekierman_manner_2018_wp.pdf` — working paper ngày 30/11/2017, trang cá nhân Hans Manner (Univ. Graz). Có ghi cảm ơn referee, nên gần với bản đăng; **số liệu có thể lệch nhẹ với bản IJF** (chưa đối chiếu).
- **Mức đọc:** **đọc toàn văn** bản WP (≈ 22 trang gồm bảng). Không xem ảnh hình.

## Mô hình
- Nền: HAR (Corsi 2009) $RV_t = \beta_0 + \beta_1 RV_{t-1} + \beta_2 RV_{t-1:t-5} + \beta_3 RV_{t-1:t-20} + \varepsilon_t$ (2.4) — **các thành phần chồng lấn** (trung bình 1, 5, 20 ngày). HARQ của Bollerslev–Patton–Quaedvlieg (2016): $\beta_1 \to \beta_1 + \gamma RQ_{t-1}^{1/2}$ (2.7) để sửa attenuation bias do sai số đo $RV_t = IV_t + \eta_t$, $\eta_t\sim N(0, 2\Delta IQ_t)$.
- **HARS** (2.8–2.9): chỉ **hệ số ngày** thay đổi: $RV_t = \beta_0 + (\beta_1 + \lambda_t)RV_{t-1} + \beta_2(\cdot) + \beta_3(\cdot) + \varepsilon_t$, $\lambda_{t+1} = \phi\lambda_t + \eta_{t+1}$, $\eta\sim N(0,\sigma_\eta^2)$. Kalman filter + (Q)MLE với $\varepsilon\sim N(0,\sigma^2_\varepsilon)$.
- Biến thể: HARSQ_All ($+\gamma RQ_t^{1/2}$ trong phương trình trạng thái), HARSQ_0.99 (chỉ khi RQ vượt quantile 99% trong mẫu), HARM (trộn HARQ và HARS với trọng số ψ), **HARL** (HAR trên log RV, 2.13) và **HARSL** (state-space trên log RV, 2.14–2.15). Dự báo mức RV từ log: $\widehat{RV}_{t+1|t} = \exp(\widehat{\log RV}_{t+1|t} + \hat\sigma^2_\varepsilon/2 + \log(RV_t)^2 \mathrm{Var}(\lambda_{t+1|t})/2)$ (hiệu chỉnh log-normal có cả bất định trạng thái).

## Dữ liệu và thiết kế
- 40 cổ phiếu S&P 500, RV 5 phút (QuantData), 3/1/2000–31/12/2014 (3.773 ngày). In-sample ban đầu 4 năm (1.004 ngày); OOS 2/1/2004–31/12/2014 (2.769 ngày); **rolling 4 năm, ước lượng lại mỗi ngày**. Hai giai đoạn con: khủng hoảng 8/2007–12/2009 (611 ngày), yên ả 2012–2013 (502 ngày).
- Loss MSE và QLIKE $= RV_t/\widehat{RV} - \log(RV_t/\widehat{RV}) - 1$, chuẩn hóa theo HAR; MCS (α = 0,1, block bootstrap độ dài 20, 10.000 lần).

## Kết quả (số liệu)
- Ước lượng toàn mẫu: φ của HARS **nhỏ và âm** (trung bình −0,074 trên 40 mã); λ_t tương quan ≈ 0,56 với $\hat\gamma RQ^{1/2}_{t-1}$ (Table 4) → trạng thái chủ yếu bắt sai số đo, không phải drift chậm. Với HARSL, φ ≈ 0,42–0,49 (mean/median), tức biến thiên mượt hơn, tác giả diễn giải là sai đặc tả.
- **OOS toàn kỳ (Table 6, trung bình loss tương đối so với HAR; MCS = số mã/40 nằm trong MCS):**

  | | HAR | HARQ | HARS | HARSQ_All | HARSQ_.99 | HARM | HARL | HARSL |
  |---|---|---|---|---|---|---|---|---|
  | MSE | 1,000 | 0,919 | 0,831 | 0,920 | 0,932 | 0,919 | **0,830** | 0,918 |
  | QLIKE | 1,000 | 0,975 | 0,906 | 0,956 | 0,921 | 0,936 | 0,887 | **0,886** |
  | MCS (QLIKE) | 0 | 6 | 32 | 24 | 27 | 24 | 38 | **40** |

  - Khủng hoảng: HARS tốt nhất theo MSE (0,810); HARSL tốt nhất theo QLIKE (0,914). Yên ả: HARSL tốt nhất cả hai (MSE 0,852; QLIKE 0,851; MCS 40/40), HARL kế tiếp (QLIKE 0,868; MCS 34).
- Kết luận tác giả: mô hình trên **log RV** tốt hơn mô hình mức, kể cả khi mục tiêu là RV; **lợi ích của hệ số thay đổi theo thời gian nhỏ hơn hẳn với log RV** (HARL 0,887 → HARSL 0,886 QLIKE).

## Hệ quả cụ thể cho AU-A / VN-A / VN-B
1. **Novelty:** HAR có hệ số thay đổi theo thời gian (latent AR(1) trên hệ số ngày, Kalman) đã có. AU-A không được nhận "HAR thay đổi theo thời gian" là mới; đóng góp chỉ có thể nằm ở cơ chế (forgetting toàn tham số + SMC) và đánh giá dự báo mật độ.
2. **Kỳ vọng hiệu ứng nhỏ:** AU-A/VN-A dùng **log proxy** (log GK/YZ). Bằng chứng ở đây: với log RV, TVP chỉ cải thiện QLIKE ≈ 0,1 điểm phần trăm so với HARL. Với proxy range nhiễu hơn RV 5 phút nhiều, phần lợi từ forgetting có thể còn khó phát hiện hơn. Cần (i) báo cáo MDE cho chênh lệch log score/QLIKE và (ii) chuẩn bị diễn giải kết quả "không khác biệt".
3. **Baseline nên thêm (rẻ, bắt buộc nếu tự nhận TVP):**
   - **HARL** (log-HAR OLS, rolling 4 năm và expanding) — đây là baseline khó thắng nhất trong bài.
   - **HARSL**: Kalman + MLE, chỉ $\beta_1$ thay đổi theo AR(1). Cài bằng `statsmodels` (UnobservedComponents/MLEModel) trong vài chục dòng. Đây là đối thủ "TVP tần suất" trực tiếp cho forgetting Bayes.
   - Khi đổi từ dự báo log sang phương sai/mật độ lợi suất, dùng hiệu chỉnh log-normal như (2.14) — AU-A cần cùng một quy tắc chuyển đổi cho mọi mô hình để công bằng.
4. **Thiết kế:** bài dùng HAR **chồng lấn** (1, 5, 20); AU-A chọn **không chồng lấn** theo R1 M7 — hai cách tương đương về tái tham số hóa, nhưng khi so hệ số với literature cần chuyển đổi. Nên ghi chú điều này. Rolling 4 năm ≈ 1.000 ngày → tương ứng λ ≈ 0,999 theo "cửa sổ hiệu dụng" $1/(1-\lambda)$; nên đặt lưới λ để có một điểm khớp với rolling 4 năm và một điểm ngắn hơn.
5. **Không có MCS/DM trên log score mật độ**; bài chỉ dự báo điểm. AU-A có lợi thế ở dự báo mật độ, nhưng cũng phải báo cáo QLIKE điểm để so được với dòng literature này.
6. VN-B: không liên quan trực tiếp.
