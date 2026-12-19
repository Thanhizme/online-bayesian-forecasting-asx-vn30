# Sự kiện COVID & hiệu ứng lịch (Tết) ở VN — 2 paper

## 1. Hung, Hue & Duong (2021) — The Impact of COVID-19 on Stock Market Returns in Vietnam
- **Trích dẫn**: Dao, V. H., Nguyen, T. M. H., & Vu, T. D. (2021). *Journal of Risk and Financial Management*, 14(9), 441. https://doi.org/10.3390/jrfm14090441 (CC BY)
- **Link**: file `jrfm_2021_covid_returns_vn.pdf`. Mức đọc: abstract, data, kết quả, thảo luận.
- **Dữ liệu**: lợi suất ngày 733 mã (388 HOSE, 345 HNX), 2/1/2020–13/12/2020.
- **Phương pháp**: panel random effects; biến số ca nhiễm mới ngày t−1, log vốn hóa, P/B; dummy giai đoạn trước phong tỏa / phong tỏa / làn sóng 2; tương tác ngành.
- **Kết quả**: số ca ↑ → lợi suất ↓ (sig); giai đoạn trước phong tỏa tác động âm mạnh nhất; **dummy phong tỏa dương** (thị trường hồi phục mạnh khi phong tỏa — gắn với dòng tiền NĐT mới); tài chính chịu ảnh hưởng mạnh nhất. VN-Index giảm mạnh 31/12/2019–30/3/2020.
- **Hạn chế**: một năm, hồi quy đồng thời, không kiểm định dự báo.
- **Liên quan**: xác nhận **regime COVID gồm 2 pha ngược chiều** trong 2020 (sụp Q1 rồi bùng nổ dòng tiền F0) → thử nghiệm tự nhiên cho detector online: phát hiện được chuyển pha sau bao nhiêu phiên?

## 2. Truong & Friday (2021) — The January Effect and Lunar New Year Influences in Frontier Markets: Evidence from Vietnam
- **Trích dẫn**: *International Journal of Economics and Financial Issues*, 11(2), 28–34. https://doi.org/10.32479/ijefi.10928 (CC BY)
- **Link**: file `ijefi_calendar_vn.pdf`. Mức đọc: abstract, data, kết quả.
- **Dữ liệu**: VN-Index tuần, 7/1/2009–26/12/2018.
- **Phương pháp**: OLS + GARCH(1,1) với dummy tháng; chia mẫu theo Tết rơi vào tháng 1 hay tháng 2.
- **Kết quả**: January effect có (sig 1% với GARCH) nhưng **chỉ khi Tết rơi vào tháng 2**; biến mất khi Tết ở tháng 1 → hiệu ứng tiền-Tết chứ không phải tax-loss selling.
- **Hạn chế**: 10 năm (≈10 quan sát tháng 1), multiple testing nhiều tháng.
- **Liên quan**: biến lịch **Tết âm lịch** (và nghỉ lễ dài 7–9 ngày, phiên ngay trước/sau) nên đưa vào mô hình như covariate/known effect; nghỉ dài → overnight risk lớn, cần xử lý return qua kỳ nghỉ (gap) khác với return ngày thường trong likelihood.
- Paper lịch liên quan (không đọc toàn văn): Le & Do (2016, J. Int. Econ. & Management) — holiday và turn-of-month effect có ở HOSE 2000–2014; Truong & Friday (2021, IJFS) — hiệu ứng thứ Hai âm biến mất sau khi có VN30F (xem `vn30f_truong_friday_series.md`).
