# He (2021) — Monetary Policy, Equity Markets and the Information Effect (RBA RDP 2021-04)

- **Trích dẫn:** He, C. (2021). *Monetary Policy, Equity Markets and the Information Effect.* Reserve Bank of Australia Research Discussion Paper 2021-04. https://doi.org/10.47688/rdp2021-04 (CC BY 4.0).
- **Link:** https://www.rba.gov.au/publications/rdp/2021/2021-04.html ; PDF local `lit-review/papers/australia/rba_rdp2021-04_monpol_equity.pdf`
- **Mức đọc:** Đọc kỹ tóm tắt, dữ liệu & phương pháp (mục 4), kết quả ASX 200 (5.1), robustness (8.2 GFC, 8.5 structural break), thảo luận/hạn chế (9). Lướt phần sector và Governor speeches.
- **Loại:** Working paper ngân hàng trung ương (không peer-reviewed theo nghĩa tạp chí, nhưng nguồn chính thức, chất lượng cao).

## Câu hỏi nghiên cứu
Một cú sốc thắt chặt tiền tệ bất ngờ của RBA làm giá cổ phiếu Úc tăng (information effect) hay giảm (kênh truyền dẫn chuẩn)? Kênh nào: kỳ vọng lợi nhuận hay tỷ lệ chiết khấu?

## Dữ liệu & giai đoạn
- Chỉ số **ASX 200 tần suất 10 phút** (Refinitiv), **04/2001–05/2020**.
- Cú sốc tiền tệ: thay đổi giá **OIS** 8 kỳ hạn (1 tháng–1 năm) trong cửa sổ **30 phút trước – 90 phút sau** công bố của RBA (cửa sổ rộng hơn nghiên cứu Mỹ vì thị trường OIS Úc nhỏ); PCA, nhân tố thứ nhất giải thích **95,7%** biến động; độ lệch chuẩn cú sốc ≈ **6 bps**, các cú sốc lớn tập trung quanh GFC.
- Kỳ vọng lợi nhuận: I/B/E/S, dự báo tăng trưởng EPS ASX 200 & ngành GICS hàng tuần, 02/2006–02/2020.
- Ghi chú thể chế: trước 2008 RBA công bố lúc **9:30**, từ 2008 lúc **14:30** (giờ Sydney) — quan trọng khi gắn ngày công bố với dữ liệu ngày.

## Phương pháp
Hồi quy sự kiện: Δlog(ASX200) trong cửa sổ = α + β·(cú sốc OIS) + ε; sai số Newey-West; robustness: bỏ GFC (09/2008–04/2009), tách thắt chặt/nới lỏng, có/không thay đổi lãi suất, kiểm định Bai–Perron về độ ổn định tham số.

## Kết quả chính
- Cú sốc thắt chặt **100 bps** trên đường OIS → **ASX 200 giảm ≈ 3%** (có ý nghĩa ở mọi mức thông thường); nhỏ hơn ước lượng Mỹ (≈3–8%).
- Dùng **thay đổi lãi suất tiền mặt thực tế** thay cho cú sốc → hệ số ≈ **0,04**, không khác 0: thị trường đã định giá trước các thay đổi dự đoán được.
- Phân tích dự báo EPS: thắt chặt làm **giảm kỳ vọng tăng trưởng lợi nhuận**, rộng khắp nhưng mạnh nhất ở **ngành nhạy tỷ giá** (kênh AUD).
- Ngoại lệ: **bài phát biểu của Thống đốc RBA** tạo phản ứng giống information effect.
- Bai–Perron: 2 điểm gãy (02/2009, 06/2010) quanh GFC nhưng hệ số tương tác không có ý nghĩa → bằng chứng gãy cấu trúc yếu.

## Hạn chế
- Chỉ đo phản ứng tức thời (intraday), không phải dự báo lợi suất ngày; cú sốc nhỏ → công suất thống kê hạn chế; cần dữ liệu OIS intraday (không miễn phí).

## Liên quan tới dự án
- Với dữ liệu ngày miễn phí, **không nên dùng "thay đổi lãi suất RBA" như covariate thô** — đã được định giá trước; cái có giá trị là **phần bất ngờ**, mà đo được cần OIS/futures 30 ngày (dữ liệu trả phí). Thay thế khả thi: lợi suất trái phiếu 2/3 năm (RBA table F2, dữ liệu ngày) quanh ngày họp.
- **Ngày họp RBA** là biến sự kiện tự nhiên cho mô hình Bayes online: có thể cho phép phương sai quá trình (process noise) lớn hơn ở ngày công bố → mô hình hóa "cú nhảy" tham số.
- Kênh tỷ giá → tương tác AUD × chính sách tiền tệ là covariate hợp lý cho ngành xuất khẩu (resources).
