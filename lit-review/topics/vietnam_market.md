# Thị trường chứng khoán Việt Nam — luật chơi, chi phí, literature, dữ liệu, ý tưởng đề tài

> Ngày tra cứu: 2026-11-18. Notes chi tiết: `lit-review/notes/vietnam/`; tài liệu cần tải tay: `lit-review/manual_download/vietnam.md`. Luật VN thay đổi thường xuyên: mọi con số dưới đây gắn với nguồn + ngày hiệu lực; mục nào "chưa xác minh" thì KHÔNG dùng làm giả định cứng trong backtest mà phải làm sensitivity.

---

## (a) Luật chơi & chi phí giao dịch (kèm nguồn, ngày)

### A1. Cơ chế giao dịch cổ phiếu cơ sở

| Hạng mục | Quy định | Hiệu lực / nguồn | Mức tin cậy |
|---|---|---|---|
| Biên độ giá HOSE | ±7% so với giá tham chiếu (cổ phiếu, CCQ đóng, ETF) | Duy trì từ 15/01/2013 (trước đó ±5%); nhắc lại trong Quy chế niêm yết & giao dịch ban hành kèm QĐ 22/QĐ-HĐTV ngày 16/3/2026 (theo báo chí dẫn: nguoiquansat.vn, thitruongtaichinhtiente.vn). Lịch sử 5%→7% (HOSE) và 7%→10% (HNX) năm 2013: Huang, Liu & Shu (2023, PBFJ, chú thích 8) | Cao (nhiều nguồn khớp); văn bản gốc QĐ 22 chưa đọc |
| Biên độ HNX / UPCoM | ±10% / ±15% | Nhiều nguồn CTCK (dsc.com.vn) | Trung bình–cao |
| Ngày giao dịch đầu tiên / sau tạm ngừng ≥25 phiên (HOSE) | Biên độ ±20% (nguồn 2025–2026); Huang et al. (2023) ghi 40% cho ngày niêm yết đầu (quy định cũ) | thevietnamyield.com, Huang et al. 2023 | Trung bình — **mâu thuẫn theo thời kỳ**, cần kiểm tra khi lọc dữ liệu IPO |
| Bước giá HOSE | <10.000đ: 10đ; 10.000–49.950đ: 50đ; ≥50.000đ: 100đ | Từ 2016, nhắc lại 2026 (dsc.com.vn, ebc.com) | Cao |
| Lô chẵn | 100 cổ phiếu (khớp lệnh); lô lẻ 1–99 giao dịch riêng | HOSE từ 2021; nguoiquansat.vn | Cao |
| Phiên HOSE (từ KRX 5/5/2025) | ATO 9:00–9:15; liên tục 9:15–11:30 và 13:00–14:30; ATC 14:30–14:45; thỏa thuận sau giờ 14:45–15:00 | DNSE FAQ KRX (hdsd.dnse.com.vn); thitruongtaichinhtiente.vn | Cao |
| Loại lệnh | LO, ATO, ATC, MTL (thay MP trên HOSE từ KRX), MOK/MAK (HNX). Sau KRX: ATO/ATC **không** còn ưu tiên trước LO mua trần/bán sàn đã đặt trước; sửa giá hoặc tăng KL làm mất ưu tiên thời gian | DNSE FAQ KRX | Cao |
| Hệ thống giao dịch | KRX go-live 5/5/2025 (thay hệ thống cũ HOSE), hợp nhất chức năng HOSE/HNX/VSDC | sggp.org.vn, baodautu.vn (5/5/2025) | Cao |
| Cổ phiếu bị hạn chế giao dịch | Chỉ khớp định kỳ (PCA) trong phiên trên HOSE; HNX/UPCoM chỉ thứ Sáu | DNSE FAQ KRX | Cao |

### A2. Thanh toán, margin, bán khống, T+0

| Hạng mục | Quy định | Hiệu lực / nguồn | Mức tin cậy |
|---|---|---|---|
| Chu kỳ thanh toán | T+2; từ **29/8/2022** chứng khoán & tiền về **trước 13h ngày T+2** → bán được trong **phiên chiều T+2** (trước đó: từ sáng T+3) | QĐ 109/QĐ-VSD ngày 19/8/2022; sggp.org.vn, luatvietnam.vn | Cao |
| Hệ quả cho backtest | Mua tại đóng cửa ngày t → sớm nhất bán ở phiên chiều t+2 (nếu dùng giá đóng cửa: bán tại close t+2). Holding period tối thiểu ~2 phiên. Trước 29/8/2022: tối thiểu đến phiên sáng t+3 (dùng close t+3 cho an toàn) | Suy luận từ quy định trên | — |
| Giao dịch trong ngày (T+0) & bán khống | **Chưa triển khai** cho NĐT. Khung pháp lý có trong TT 120/2020/TT-BTC (bán khống có bảo đảm) nhưng chưa vận hành; Bộ Tài chính đặt lộ trình thí điểm SBL/bán khống có kiểm soát/T+0 giai đoạn **2026–2028**, sau khi CCP vận hành (dự kiến 2027) | vietnamfinance.vn (11/11/2025); theleader.vn (11/5/2026: "chỉ có thể kiếm lời khi thị trường đi lên") | Cao cho "chưa có" tại 11/2026; lộ trình = kế hoạch |
| Pre-funding NĐT nước ngoài | TT 68/2024/TT-BTC (hiệu lực 2/11/2024): tổ chức nước ngoài được đặt mua không cần đủ 100% tiền (NPS) | theleader.vn, vietnam-briefing.com | Cao |
| Margin | Tỷ lệ ký quỹ ban đầu ≥50%, duy trì ≥30% (QĐ 87/QĐ-UBCK 2017 và sửa đổi); Sở công bố danh sách CK không đủ điều kiện margin; lãi vay margin ví dụ: Shinhan 12%/năm (27/3/2026), Pinetree 9,9%/năm (11/2025) | mbs.com.vn (bản QĐ 87), Shinhan, Pinetree biểu phí | Trung bình (văn bản sửa đổi mới nhất chưa đối chiếu) |

### A3. Phí & thuế cổ phiếu cơ sở

| Khoản | Mức | Nguồn / ngày | Ghi chú |
|---|---|---|---|
| Thuế TNCN khi bán | **0,1% giá trị bán**, từng lần, không phân biệt lãi/lỗ | Luật Thuế TNCN 109/2025/QH15, Điều 13 khoản 2 (cá nhân cư trú) & Điều 23 khoản 2 (không cư trú), hiệu lực 1/7/2026 — **đã đọc văn bản gốc**; trước đó cùng mức theo luật cũ | Có Luật 09/2026/QH16 sửa đổi luật TNCN (24/4/2026) — chưa kiểm tra có đụng điều này không |
| Thuế cổ tức tiền mặt | 5% (thực tế khấu trừ tại nguồn) | Quy định hiện hành; chưa đối chiếu điều khoản Luật 109 | chưa xác minh trong luật mới |
| Phí Sở (giá dịch vụ giao dịch) | 0,027% giá trị (cổ phiếu, CCQ niêm yết); 0,018% (ETF, UPCoM, CW) — thường **đã gồm trong phí môi giới** | TT 101/2021/TT-BTC (hiệu lực 1/1/2022, đọc qua hethongphapluat.com); TT 101 được thay bằng TT 83/2024/TT-BTC (hiệu lực 10/1/2025; cơ chế, mức cụ thể do Bộ TC quyết định) và TT 125/2026 (hiệu lực 6/10/2026) | Mức hiện hành sau 2025 **chưa xác minh**; ảnh hưởng nhỏ vì nằm trong phí CTCK |
| Phí môi giới — CTCK truyền thống | Shinhan (27/3/2026), online: 0,3% (<100tr/ngày), 0,25% (100tr–<1 tỷ), 0,15% (≥1 tỷ), đã gồm phí Sở | Biểu phí chính thức Shinhan | Đã đọc văn bản |
| Phí môi giới — CTCK phí thấp/0 | Pinetree 0,03% (từ 4/11/2025, ≈ chỉ phí Sở); DNSE quảng cáo "miễn phí giao dịch trọn đời" (điều kiện chưa xác minh) | Biểu phí Pinetree; dnse.com.vn | Pinetree: đã đọc văn bản |
| SSI, VNDirect, TCBS, VPS | Các trang so sánh ghi 0,1–0,35%, mâu thuẫn nhau | finhay, ai-hay | **chưa xác minh** (không tìm được biểu phí gốc) |
| Lưu ký | 0,27 đ/cp/tháng (VSDC, TT 101/2021); CTCK thu 0,27–0,3 đ/cp/tháng | TT 101; Shinhan; Pinetree | Nhỏ: 0,27×12/giá → ≈3,2 bps/năm (giá 10.000đ), ≈1,6 bps/năm (giá 20.000đ) |
| Phí bán giải chấp margin | 0,1% (Pinetree) | Pinetree | Chỉ khi dùng margin |

### A4. Phái sinh VN30F và chứng quyền

| Hạng mục | Quy định | Nguồn |
|---|---|---|
| Tài sản cơ sở / hệ số nhân | VN30; 100.000 VND × điểm | CTS "KRX_6 Quy định giao dịch CKPS" (8/2025) |
| Tháng đáo hạn | Tháng hiện tại, tháng kế tiếp, 2 tháng cuối 2 quý kế tiếp (4 mã cùng lúc) | CTS 2025 |
| Ngày GD cuối cùng | **Thứ Năm thứ 3** của tháng đáo hạn; thanh toán T+1; giá thanh toán cuối = TB số học chỉ số 30 phút cuối (bỏ 3 cao nhất, 3 thấp nhất của phiên liên tục) | CTS 2025 |
| Biên độ / bước giá | ±7%; 0,1 điểm | CTS 2025 |
| Giờ GD | ATO 8:45–9:00; liên tục 9:00–11:30, 13:00–14:30; ATC 14:30–14:45 | CTS 2025 |
| T+0 / short | **Được** mở/đóng vị thế trong ngày; được bán (short) — **đây là công cụ short/hedge duy nhất khả thi cho NĐT thường** | CTS 2025 |
| Giới hạn vị thế | Cá nhân 5.000 HĐ; tổ chức 10.000; chuyên nghiệp 20.000 | CTS 2025 |
| Ký quỹ ban đầu (IM) | 17% (VSDC, từ 15/12/2022; trước đó 13%) + CTCK có thể cộng thêm | nhadautu.vn | **Mức hiện hành 11/2026 chưa xác minh** |
| Phí/HĐ (một chiều) | CTCK: 5.000đ (Shinhan); Sở: 2.700đ; VSDC bù trừ: 2.550đ/HĐ (mở-đóng trong ngày 5.100đ) | Biểu phí Shinhan 27/3/2026; TT 101/2021 | Đã đọc văn bản |
| Phí quản lý TS ký quỹ | 0,0024% số dư lũy kế/ngày, tối thiểu 100.000đ, tối đa 1,6 triệu đ/TK/tháng | TT 101/2021; Shinhan | |
| Phí nộp/rút ký quỹ | ~11.000đ/lần (Shinhan) | Shinhan | |
| Thuế phái sinh | 0,1% × giá trị chuyển nhượng (tính trên giá trị HĐ × tỷ lệ IM) — theo thông lệ hiện hành | **chưa xác minh** điều khoản cụ thể | |
| Chứng quyền có bảo đảm (CW) | Phí Sở 0,018%; lô 100; giao dịch như cổ phiếu trên HOSE | TT 101/2021 | chi tiết khác chưa tra |

### A5. Room ngoại, nâng hạng, sự kiện cấu trúc

- **Room ngoại**: mặc định 49% (từ QĐ 55/2009/QĐ-TTg hiệu lực 1/6/2009; trước đó 30% từ 7/2003, 20% ban đầu — Mateus & Hoang 2021; Truong et al. 2007), ngân hàng 30%; 9/2015 cho phép nới tới 100% với ngành không hạn chế (Mateus & Hoang 2021). Nghị định 245/2025/NĐ-CP (11/9/2025) bỏ quyền ĐHĐCĐ/điều lệ tự đặt room thấp hơn; ~550 công ty phải thông báo lại room trong 12 tháng (theleader.vn, daibieunhandan.vn).
- **KRX**: room NĐTNN bị trừ **ngay khi nhập lệnh mua** (không phải khi khớp) — DNSE FAQ.
- **FTSE Russell**: công bố 10/2025 nâng VN lên Secondary Emerging, xác nhận 4/2026, **hiệu lực 21/9/2026** (theinvestor.vn; LSEG FAQ). Một nguồn (Viettonkin) nói inclusion theo từng đợt — chưa xác minh.
- **MSCI**: 24/6/2026 **không** đưa VN vào watch list; rào cản chính: room ngoại, mô hình CCP (vietnamnews.vn, vir.com.vn). Cơ hội tiếp theo: review 6/2027.
- Phái sinh VN30F ra mắt 10/8/2017 (Truong & Friday 2021, IJFS).

## (b) Đề xuất giả định phí & trượt giá cho backtest (dữ liệu NGÀY)

**Kịch bản cơ sở (base) — NĐT cá nhân, CTCK phí phổ biến, VN30/large cap:**

| Thành phần | Mua | Bán | Ghi chú |
|---|---|---|---|
| Phí môi giới (đã gồm phí Sở) | 15 bps | 15 bps | Mức 0,15% (Shinhan ≥1 tỷ/ngày; mức "phổ biến" của CTCK lớn) |
| Thuế bán | 0 | 10 bps | Luật 109/2025, Điều 13 |
| Trượt giá + nửa spread (VN30) | 5–10 bps | 5–10 bps | Bước giá 50đ trên cổ phiếu 20.000–50.000đ = 10–25 bps/tick → nửa tick ≈ 5–12 bps |
| **Tổng khứ hồi** | | | **≈ 50–60 bps** (base = 55 bps) |

- **Kịch bản thấp** (CTCK phí 0,03% như Pinetree): 3+3+10 + trượt giá 10–20 → **≈ 25–35 bps** khứ hồi.
- **Kịch bản stress** (0,25% phí, midcap): 25+25+10 + trượt 40–60 → **≈ 100–120 bps**.
- **Trượt giá theo thanh khoản** (đề xuất mô hình, cần hiệu chỉnh trên dữ liệu): slippage_bps = ½·tick_bps + k·σ_daily·sqrt(Q/ADV) (dạng square-root impact), với tick_bps = bước giá / giá; k ≈ 0,5–1; Q/ADV giới hạn ≤ 5–10% ADV20. Với cổ phiếu ngoài VN30 phải dùng ADV20 tính bằng VND.
- **Ngày chạm trần/sàn (censoring & không khớp)**:
  - Nếu close = giá trần (± 1 tick) và tín hiệu là MUA → giả định **không khớp** (hoặc chỉ khớp tỷ lệ nhỏ); nếu close = giá sàn và tín hiệu BÁN → **không khớp**, dời sang phiên kế tiếp với giá mở cửa/đóng cửa ngày đó. Đây là bias nguy hiểm nhất: các chiến lược momentum ngắn hạn "mua cổ phiếu tăng trần" trông cực tốt trên giấy (Truong et al. 2007: lợi nhuận ngày kế tiếp sau chạm trần +1,18%) nhưng thực tế gần như không mua được.
  - Return quan sát tại ngày chạm biên là **censored**: dùng mô hình censored/Tobit hoặc coi như quan sát thiếu một phần trong likelihood (liên quan trực tiếp tới particle filter: likelihood interval-censored dễ đưa vào trọng số hạt).
- **VN30F**: phí ≈ 5.000 + 2.700 + 2.550 ≈ 10.250đ/HĐ/chiều; với VN30 ≈ 1.500–2.000 điểm (giá trị HĐ 150–200 triệu đ) → ≈ 0,5–0,7 bps/chiều + thuế 0,1% × giá trị ký quỹ (≈ 0,1%×17% ≈ 1,7 bps/chiều, **chưa xác minh**) + trượt giá 1 tick (0,1 điểm ≈ 0,5 bps) → **≈ 5–6 bps khứ hồi**. Lưu ý basis và roll mỗi tháng (thứ Năm tuần 3).
- **Thanh toán**: giữ tối thiểu 2 phiên (mua close t → bán sớm nhất close t+2; trước 29/8/2022 dùng t+3). Tiền bán về T+2 (có thể ứng trước tiền bán có phí ~12%/năm — không giả định dùng).
- **Long-only/long-cash**: không short cổ phiếu cơ sở. Short/hedge chỉ qua VN30F (tracking error với danh mục ngoài VN30).

## (c) Tóm tắt literature

**C1. Price limit, regime volatility, hiệu quả theo thời gian** (notes: `truong2007_momentum_price_limits`, `farber2006_policy_anomalies`, `mateus_hoang2021_time_varying_efficiency`, `tran_tran2025_hf_dynamics`, `cuong_chau2021_bayesian_dcc_garch`, `vn30f_truong_friday_series`)
- Chạm biên tạo continuation ngày sau (+1,18% sau trần, −0,43% sau sàn; Truong et al. 2007) và cụm chạm biên (Farber et al. 2006) → return ngày là censored, autocorrelation dương một phần là cơ học.
- Thay đổi quy chế tác động lên phương sai có điều kiện (Farber et al. 2006); hiệu quả thông tin thay đổi theo thời gian, Hurst tăng mạnh 2007–2008, giảm sau 2009 (Mateus & Hoang 2021) → ủng hộ AMH / mô hình tham số thay đổi theo thời gian.
- Ứng dụng Bayes cho VN-Index rất hiếm: chỉ tìm được Bayesian DCC-GARCH (MCMC batch, tạp chí trong nước). Paper regime-switching MS-GARCH cho VN-Index (Hoang & Luu, SSRN 4867203) không tải được.
- VN30F: hiệu ứng ngày đáo hạn −0,13%; volume futures tăng volatility spot (nhóm Truong & Friday).

**C2. Cross-section: factor, momentum, reversal** (notes: `huang_liu_shu2023_factors_anomalies`, `ryan_etal2021_choosing_factors`, `momentum_vn_2022_2026_imom_entropy`, `nguyen_etal2021_bir_technical_trading`)
- Paper mạnh nhất: Huang, Liu & Shu (2023, PBFJ), 2007–2022: size (8,64%/năm) và value EP (5,78%/năm) có; **phần bù thị trường 9,01%/năm nhưng không có ý nghĩa** do vol cao; **momentum 12-2 không có ý nghĩa**; VN-4 (MKT, SMB, EP, turnover) giải thích gần hết anomaly trừ **reversal 1 tuần** (chân long +0,23%/tuần) và abnormal turnover. Turnover phản ánh đầu cơ cá nhân.
- Momentum: kết quả mâu thuẫn theo giai đoạn/định nghĩa (Vo & Truong 2018 có; Nguyen 2012 chỉ 1 tuần; Fang et al. 2017, Hoang & Phan 2019 không). Momentum ngắn hạn 1–5 ngày có ở thời kỳ đầu (Truong et al. 2007) và ở VN30 2013–2018 sau phí 25 bps/chiều (Nguyen et al. 2021, BIR) — nhưng không xét T+2. IMOM 0,79%/tháng và **phụ thuộc trạng thái thị trường** (Hoang et al. 2022).
- FF5 > FF3, HML không thừa (Ryan et al. 2021, 2007–2015) — kết luận factor nhạy với giai đoạn mẫu.

**C3. Hành vi: herding, NĐT cá nhân, khối ngoại** (note: `herding_foreign_flows_vn`)
- NĐT cá nhân ≈ 85–90% khối lượng (≈90% thời 2000–2006 theo Truong et al. 2007; 85,8% cuối 2019 theo Truong et al. 2022). Herding được ghi nhận nhất quán, mạnh hơn khi thị trường biến động (Vo & Phan 2017, 2019 — chỉ đọc abstract; Nguyen 2022).
- Mua ròng khối ngoại ↓ volatility, ↑ thanh khoản ngắn hạn (Nhung et al. 2023); nới room 2009 cải thiện hiệu quả, 2015 thì không (Mateus & Hoang 2021).

**C4. Sự kiện & lịch** (note: `events_covid_calendar_vn`)
- COVID 2020: hai pha ngược chiều (sụp Q1, bùng nổ khi phong tỏa với dòng tiền NĐT mới) (Hung et al. 2021). Hiệu ứng tháng 1 thực chất là tiền-Tết (Truong & Friday 2021).

**C5. ML/deep learning** (note: `ml_forecasting_vn_lstm`): phần lớn dự báo mức giá, test ngắn, không phí, không baseline → không chứng minh predictability.

**C6. Regime tự nhiên để kiểm tra (gợi ý, mốc từ báo chí/paper):**

| Giai đoạn | Đặc điểm | Nguồn |
|---|---|---|
| 2006–3/2007 bong bóng; 2008 sụp | Hurst tăng mạnh, herding cá nhân | Mateus & Hoang 2021 |
| 6/2009 nới room 49%, phục hồi | hiệu quả cải thiện | Mateus & Hoang 2021 |
| 2011–2012 thắt chặt tiền tệ, khủng hoảng ngân hàng | regime giảm/vol cao | chưa có paper đọc — **chưa xác minh chi tiết** |
| 15/1/2013 biên độ 5→7% (HOSE) | break cơ chế | Huang et al. 2023; Farber et al. (cơ chế tương tự) |
| 8/2017 ra mắt VN30F | thay đổi vi cấu trúc; hiệu ứng thứ Hai biến mất | Truong & Friday 2021 |
| Q1/2020 COVID sụp; 4/2020–2021 dòng tiền F0 | hai pha | Hung et al. 2021; báo chí (tài khoản mở mới kỷ lục) |
| 2022: 25/4 margin call; 8/10 bắt lãnh đạo Vạn Thịnh Phát, đóng băng TPDN; VN-Index −34% từ đỉnh 6/1 tới 11/10 | regime khủng hoảng thanh khoản/tín dụng | báo chí (vietstock, theinvestor) — không phải paper |
| 29/8/2022 T+2 rút ngắn (bán chiều T+2) | break vi cấu trúc | QĐ 109/QĐ-VSD |
| 5/5/2025 KRX; 10/2025 FTSE công bố nâng hạng; 21/9/2026 hiệu lực | thay đổi vi cấu trúc + dòng vốn chỉ số | báo chí, LSEG |

**C7. Khoảng trống nghiên cứu (research gap) — theo những gì tôi tìm được tới 11/2026:**
1. **Không tìm thấy** ứng dụng SMC/particle filter/online Bayesian cho TTCK VN; Bayes duy nhất là MCMC batch (DCC-GARCH). Regime-switching cho VN-Index chỉ có MS-GARCH tần số (Hoang & Luu, chưa đọc).
2. Chưa có paper xử lý **price-limit censoring** trong mô hình regime/volatility VN (GARCH ở VN đều coi return chạm biên là quan sát thường).
3. Gần như không paper backtest nào ở VN mô hình đúng **T+2 + không short + không khớp ở trần/sàn + phí thực tế** đồng thời.
4. Bằng chứng anomaly phụ thuộc trạng thái (IMOM theo market state; hiệu quả thay đổi theo thời gian) nhưng chưa ai dùng **xác suất regime online** để điều kiện hóa tín hiệu và đánh giá out-of-sample.
5. Literature dùng chủ yếu Datastream/FiinPro; không có pipeline mở, tái lập được với dữ liệu miễn phí và danh sách VN30 point-in-time.

## (d) Nguồn dữ liệu miễn phí & rủi ro

| Nguồn | Nội dung | Độ tin cậy | Rủi ro / ghi chú |
|---|---|---|---|
| **vnstock** (Python, thinh-vu) | Wrapper gọi API công khai của CTCK: VCI (Vietcap), KBS, MSN; TCBS **deprecated, bỏ ở v3.5.0** (docs vnstocks.com); VCI không chạy trên Colab/Kaggle | Trung bình | **Giấy phép mới công bố 10/11/2026, áp dụng 30/11/2026**: bản Cộng đồng chỉ cho mục đích cá nhân/học tập/nghiên cứu; bản phát hành có hạn 365 ngày, hết hạn thì lời gọi dữ liệu bị từ chối; các bản trước thế hệ 6 ngừng chạy từ 10/11/2026 (README GitHub). **Cấm phân phối lại dữ liệu** — dữ liệu thuộc nguồn. Ví dụ docs ghi gói Community 60 request/phút (chưa xác minh là giới hạn chính thức). → **Rủi ro tái lập cao**: phải lưu snapshot dữ liệu cục bộ (không commit lên GitHub), ghi version + ngày tải + nguồn; repo công khai chỉ chứa script tải. |
| cafef.vn (dữ liệu lịch sử) | Giá lịch sử có cột giá điều chỉnh và chưa điều chỉnh, khớp lệnh/thỏa thuận | Trung bình | Không có API chính thức; scraping có thể trái điều khoản — **chưa xác minh điều khoản**; phương pháp điều chỉnh không công bố rõ |
| investing.com | VN-Index, VN30, VN30F lịch sử | Trung bình | Điều khoản cấm scraping/tải tự động (thông lệ — chưa đọc ToS lần này); dữ liệu VN30F liên tục (continuous) phải tự roll |
| stooq | Có thể không có VN-Index | — | **chưa xác minh** |
| HOSE (hsx.vn), HNX, VSDC | Thông báo chính thức: thành phần VN30 mỗi kỳ, hủy niêm yết, chia tách/cổ tức (ngày GDKHQ) | Cao (nguồn gốc) | Thủ công, PDF; dùng để dựng **danh sách VN30 point-in-time** và lịch sự kiện doanh nghiệp |
| Datastream/FiinPro/Bloomberg | Dữ liệu chuẩn của literature | Cao | Trả phí; UTS có thể có Datastream/Refinitiv qua thư viện — nên hỏi |

**Các rủi ro dữ liệu cụ thể của VN:**
- **Điều chỉnh giá**: VN chia cổ tức bằng cổ phiếu/thưởng/phát hành quyền mua rất thường xuyên → giá chưa điều chỉnh có cú rơi giả tại ngày GDKHQ (giá tham chiếu bị điều chỉnh xuống). Mỗi nguồn điều chỉnh khác nhau (có nguồn chỉ điều chỉnh cổ tức cổ phiếu, không điều chỉnh cổ tức tiền). → Lấy cả giá thô + tự điều chỉnh bằng lịch sự kiện HOSE/VSDC; kiểm tra chéo 2 nguồn.
- **Price-limit check bằng giá thô**: xác định ngày chạm trần/sàn phải dùng giá **chưa điều chỉnh** + giá tham chiếu của Sở (giá tham chiếu ngày GDKHQ đã điều chỉnh) — dùng giá điều chỉnh sẽ phân loại sai.
- **Survivorship**: API CTCK thường chỉ trả mã đang niêm yết; mã hủy niêm yết/chuyển sàn (HOSE→HNX/UPCoM) dễ mất. Với dự án tập trung **VN-Index/VN30 + VN30 point-in-time** thì rủi ro nhỏ hơn, nhưng phải dựng lịch sử thành phần VN30 (xem bán niên tháng 1 & 7; theo Quy tắc 4.0 từ 3/2025 công bố thứ Tư tuần 3, hiệu lực đầu tháng 2/8 — ngày cụ thể theo từng kỳ). Dùng thành phần VN30 hiện tại cho quá khứ = look-ahead.
- **Chỉ số**: VN-Index tính trên mọi mã HOSE (gồm mã kém thanh khoản → stale prices); VN30 thanh khoản hơn và có VN30F để giao dịch. Khuyến nghị dùng **VN30 làm đối tượng chính**, VN-Index làm robustness.
- **Ngày nghỉ**: Tết 7–9 ngày; lịch nghỉ thay đổi hằng năm → gap return.
- **Lỗi dữ liệu**: lọc |return| vượt biên độ + tolerance (ngoại trừ ngày niêm yết đầu/GDKHQ), như Ryan et al. (2021) lọc |r| > 50%.

## (e) Ý tưởng đề tài phù hợp riêng VN (dữ liệu ngày)

**Ý tưởng 1 (Bayes online, ưu tiên số 1): Regime volatility online cho VN30 với likelihood censored theo biên độ giá, dùng để timing long-VN30 / cash (hoặc hedge VN30F).**
- *Câu hỏi*: Particle filter cho mô hình regime-switching stochastic volatility, có likelihood **interval-censored** tại ngày chạm biên, có phát hiện chuyển regime nhanh hơn và cho quyết định timing tốt hơn so với MS-GARCH/HMM batch và rolling-window?
- *Mô hình*: SV hoặc MS-SV 2–3 regime, sai số Student-t; return quan sát r_t; nếu cổ phiếu/chỉ số chạm biên (với chỉ số: dùng tỉ trọng mã VN30 chạm biên làm quan sát phụ) → likelihood P(r* ≥ limit). SMC với parameter learning (Liu–West hoặc SMC² nếu kịp).
- *Tín hiệu*: P(regime high-vol | F_t) > ngưỡng → giảm vị thế VN30 về cash (long-only) hoặc short VN30F để hedge (từ 8/2017).
- *Ràng buộc*: quyết định tại close t, thực thi close t+1 (hoặc ATC), T+2 với cổ phiếu/ETF; VN30F T+0.
- *Baseline*: buy-and-hold VN30; 200-ngày MA timing; vol-targeting với EWMA/GARCH; HMM batch (re-fit walk-forward); MS-GARCH (Hoang & Luu).
- *Metric*: Sharpe, max drawdown, Calmar, turnover, phí; độ trễ phát hiện quanh mốc C6; log predictive score; CRPS cho dự báo vol.
- *Rủi ro*: ít sự kiện khủng hoảng (≈4–6) → thống kê yếu; overfit ngưỡng; VN30 chỉ có từ 2/2009.
- *Novelty*: chưa thấy SMC + censoring cho TTCK VN (gap 1, 2).

**Ý tưởng 2 (Bayes online): Hệ số tự tương quan/hiệu quả thị trường thay đổi theo thời gian (TVP-AR) ước lượng bằng particle filter — "Adaptive Market Hypothesis online" cho VN-Index/VN30.**
- *Câu hỏi*: Mức độ predictability (φ_t trong r_t = μ_t + φ_t r_{t−1} + σ_t ε_t) thay đổi thế nào qua các mốc chính sách (biên độ 2013, T+2 2022, KRX 2025, nâng hạng 2026)? Có trading value khi φ_t posterior dương/âm rõ?
- *Mô hình*: state-space random-walk cho (μ_t, φ_t, log σ_t), SMC; so với rolling OLS/rolling Hurst (Mateus & Hoang 2021).
- *Tín hiệu*: long VN30 khi E[φ_t]·r_{t−1} > chi phí; ngược lại cash. Hoặc chỉ dùng như công cụ đo lường (paper thuần econometrics, không cần chiến lược).
- *Baseline*: rolling-window AR(1), variance ratio rolling.
- *Rủi ro*: autocorrelation chỉ số do stale prices → phải dùng VN30 và/hoặc VN30F/ETF để phân biệt; hiệu ứng nhỏ không vượt phí.
- *Novelty*: định lượng AMH ở VN với uncertainty Bayes, đánh giá mốc cấu trúc biết trước.

**Ý tưởng 3 (cross-section, không bắt buộc Bayes): Short-term reversal long-only trong VN30 point-in-time có sống sót sau T+2, phí, price-limit không? Có phụ thuộc regime không?**
- *Câu hỏi*: Reversal 1 tuần (anomaly duy nhất sống sót VN-4 của Huang et al. 2023) có lợi nhuận long-only sau 55 bps khứ hồi, giữ ≥ 2 phiên, không mua được ở trần?
- *Tín hiệu*: mua quintile thua tuần trước, turnover thấp (mua ở giá sàn thường khớp được vì dư bán, nhưng cần mô hình khớp một phần; loại mã đóng cửa ở trần); rebalance tuần; hedge beta bằng VN30F (tùy chọn).
- *Điều kiện hóa*: bật chiến lược theo posterior regime từ ý tưởng 1 (kết nối 2 phần dự án).
- *Baseline*: VN30 equal-weight buy-and-hold; momentum 12-2; reversal không điều kiện.
- *Metric*: alpha VN-4/CAPM, Sharpe sau phí, turnover, capacity (ADV).
- *Rủi ro*: 30 mã → danh mục ít mã, nhiễu; data-snooping nếu thử nhiều cửa sổ → pre-register.

**Ý tưởng 4 (hedge/derivatives): Basis và hedge VN30F theo regime** — tỉ lệ hedge tối ưu động (Kalman/DCC Bayes) giữa danh mục VN30 và VN30F, tính phí roll thứ Năm tuần 3; câu hỏi: hedge theo regime có giảm drawdown 2018/2020/2022 hiệu quả hơn hedge tĩnh? Dữ liệu VN30F liên tục cần tự roll (rủi ro dữ liệu).

**Ý tưởng 5 (sự kiện): Phát hiện online break do thay đổi cấu trúc thị trường** — dùng BOCPD (Adams–MacKay) hoặc SMC changepoint để kiểm tra các mốc 2013/2017/2022/2025/2026 có tạo break về volatility, autocorrelation, tần suất chạm biên; đóng góp mô tả/policy, rủi ro thấp, nhưng giá trị trading thấp.

## (f) Giả định & ghi chú

1. Mọi giả định phí là **cho NĐT cá nhân trong nước** (tổ chức nước ngoài có phí/thuế khác). Base: 55 bps khứ hồi cổ phiếu VN30; sensitivity 30 / 55 / 110 bps.
2. Thuế bán 0,1% đã kiểm chứng trực tiếp trong Luật 109/2025/QH15 (Điều 13.2); trước 1/7/2026 cùng mức theo luật cũ (thông lệ, không đọc lại văn bản cũ). Luật 09/2026/QH16 sửa đổi luật TNCN chưa kiểm tra.
3. Phí Sở 0,027% là theo TT 101/2021 (2022–1/2025); mức sau TT 83/2024 chưa xác minh — không quan trọng vì đã gồm trong phí CTCK.
4. IM VN30F 17% là mức gần nhất tìm được (12/2022); thuế phái sinh chưa xác minh điều khoản.
5. Biên độ ngày đầu niêm yết/hết tạm ngừng: ±20% (nguồn 2025–26) vs 40% (Huang et al. 2023, quy định cũ) → không quan trọng nếu chỉ dùng VN30/chỉ số, nhưng phải loại ngày đặc biệt khỏi phát hiện chạm biên.
6. Không có bán khống/T+0 cổ phiếu đến 11/2026; nếu thí điểm 2026–2028 diễn ra trong lúc làm dự án — **không** đưa vào backtest lịch sử.
7. Mốc regime 2011–2012 và 2022 chủ yếu từ báo chí; cần paper/nguồn chính thức nếu đưa vào báo cáo.
8. Đọc toàn văn hoặc các phần chính của 20 tài liệu (17 file paper + ghi chung); 2 paper đánh giá độ tin cậy thấp (Nguyen & Nguyen 2025; Vu et al. 2026 về phương pháp backtest). Các paper herding chủ chốt (Vo & Phan) và regime (Hoang & Luu) **chỉ đọc abstract** — xem `manual_download/vietnam.md`.
9. Mọi lần thử chiến lược sau này phải ghi log (theo CLAUDE.md dự án); ý tưởng 3 đặc biệt dễ data-snooping.
