# Herding & dòng vốn ngoại ở VN — 3 paper đọc được + tổng quan các paper không tải được

## 1. Nhung, Anh & Thanh (2023) — Foreign investor trading and stock market stability: Evidence from VN30
- **Trích dẫn**: Nguyen, T. N., Dinh, T. Q. A., & Pham, T. T. (2023). *VNU Journal of Economics and Business*, 3(2), 69–78. Link: https://jeb.ueb.edu.vn/index.php/jeb/article/download/156/232 — file `jeb_foreign_net_trading_vn.pdf`. Mức đọc: abstract, data, kết quả.
- **Dữ liệu**: 30 mã VN30, 2/2012–9/2022 (FiinPro). **Phương pháp**: VECM.
- **Kết quả**: giá trị mua ròng của khối ngoại ↑ → thanh khoản ↑, volatility ↓ **ngắn hạn**; không có quan hệ dài hạn.
- **Hạn chế**: VECM trên tập VN30 hiện tại (survivorship), nhân quả ngược (khối ngoại mua khi thị trường đã ổn định).
- **Liên quan**: dòng tiền khối ngoại (công bố cuối ngày, đã biết trước phiên sau) là **covariate khả dĩ cho xác suất chuyển regime**. Bối cảnh 2024–2025: khối ngoại bán ròng kỷ lục (~92,5 nghìn tỷ đ 2024; ~121 nghìn tỷ đ 2025 theo vietnamnews/vietstock — số liệu báo chí, chưa đối chiếu nguồn gốc).

## 2. Nguyen (2022) — A Study of Herding Behavior on Vietnam Stock Market
- *Journal of Economics, Finance and Accounting Studies*, 4(4). https://doi.org/10.32996/jefas.2022.4.4.12 — file `jefas_2022_herding_vn.pdf`. Mức đọc: abstract + kết quả.
- CSAD (Chang–Cheng–Khorana 2000); herding tồn tại, mạnh hơn khi thị trường biến động mạnh (lên hoặc xuống); ảnh hưởng từ thị trường Singapore. Tạp chí chất lượng thấp — chỉ dùng làm bằng chứng phụ.

## 3. Nguyen & Nguyen (2025) — Herding Behaviour and Volatility Transmission Mechanisms (Asian Business Research Journal 10(9))
- File `nguyen_nguyen_2025_herding_vol_transmission_vn.pdf`. Claim: 1 SD herding → +23,7% conditional volatility (378 mã, 2005–2017, system GMM).
- **Độ tin cậy rất thấp**: tác giả ghi đơn vị là trường phổ thông (Vinschool, THPT Bình Minh), tạp chí ít uy tín. **Không dùng làm căn cứ.**

## Paper quan trọng KHÔNG tải được (đã ghi vào manual_download/vietnam.md) — chỉ biết qua abstract/trích dẫn
- **Vo & Phan (2017)**, "Further evidence on the herd behavior in Vietnam stock market", *J. Behavioral & Experimental Finance* 13: 33–41 — herding bất đối xứng theo trạng thái thị trường và volume (theo abstract EconPapers). Có bản SSRN 2896779 (bị chặn tải tự động).
- **Vo & Phan (2019)**, "Herd behavior and idiosyncratic volatility in a frontier market", *Pacific-Basin Finance Journal* 53: 321–330 — herding 2005–2016, khác nhau theo mức IVOL.
- **Phan et al. (2023)**, "Herd behavior in Vietnam's stock market: Impacts of COVID-19", *Cogent Economics & Finance* 11(2) (OA, CC BY; tải tự động bị chặn) — herding mạnh hơn ở HOSE/HNX so với UPCoM; chủ yếu herding có chủ đích; COVID không làm tăng herding (theo abstract).

## Tổng hợp cho dự án
Herding cá nhân (≈85% khối lượng là NĐT cá nhân — Truong et al. 2022, Risks) mạnh nhất trong giai đoạn biến động → regime "high-vol" ở VN đồng thời là regime herding: tương quan chéo tăng, dispersion (CSAD) giảm. **CSAD/cross-sectional dispersion** hằng ngày tính được từ dữ liệu ngày → covariate/quan sát phụ cho mô hình regime.
