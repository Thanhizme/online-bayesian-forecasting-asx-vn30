# Atkin, Hartstein & Jääskelä (2021) — Determinants of the Australian Dollar Over Recent Years (RBA Bulletin)

- **Trích dẫn:** Atkin, T., Hartstein, I., & Jääskelä, J. (2021). Determinants of the Australian Dollar Over Recent Years. *Reserve Bank of Australia Bulletin*, March 2021, 72–80.
- **Link:** https://www.rba.gov.au/publications/bulletin/2021/mar/determinants-of-the-australian-dollar-over-recent-years.html ; local `lit-review/papers/australia/rba_bulletin_2021mar_aud_determinants.pdf`
- **Mức đọc:** Đọc toàn văn (11 trang). Loại: bài tổng quan chính sách của ngân hàng trung ương (không peer-reviewed), dùng làm nền cho covariate AUD/hàng hóa.

## Câu hỏi
Điều gì quyết định tỷ giá AUD (TWI) giai đoạn sau bùng nổ khai khoáng (2013–2021)?

## Nội dung & số liệu chính
- Hai yếu tố cơ bản trung–dài hạn: **điều kiện thương mại (terms of trade)** và **chênh lệch lãi suất** Úc so với các nền kinh tế lớn (G3: Mỹ, Nhật, Đức, theo GDP). Mô hình nhìn trước Chapman, Jääskelä & Smith (2018).
- Ước lượng: terms of trade dự báo **tăng 10% → AUD real TWI tăng ≈ 5–7%**.
- Chênh lệch lãi suất 3 năm với các nền kinh tế lớn **giảm hơn 2 điểm %** kể từ 2013 → động lực chính khiến AUD mất giá; RBA hạ lãi suất từ 3% xuống 0,1%, kiểm soát lợi suất AGS 3 năm (03/2020, chỉnh 11/2020).
- **Tương quan tuần AUD–chỉ số giá hàng hóa RBA (ICP) thay đổi theo thời gian**: thường dương, nhưng **≈ 0 từ cuối 2017 đến 2019** (giá quặng sắt tăng 2019 do gián đoạn cung tạm thời ở Brazil/Úc — cú sốc cung tạm thời không truyền sang tỷ giá); gắn kết lại từ cuối 2020 (cầu thép Trung Quốc).
- Mô hình nhân tố giá hàng hóa (Cunningham & Smith 2019) tách biến động quặng sắt thành phần riêng / chung hàng rời / chung mọi hàng hóa.
- **AUD là đồng tiền "nhạy rủi ro"**: tương quan 6 tháng giữa thay đổi tuần AUD và **S&P 500** cao trong 2020 và GFC; cơ chế gồm **phòng hộ động của quỹ super** (giữ tỷ lệ hedge cố định → bán AUD khi cổ phiếu Mỹ giảm) và tháo carry trade.

## Hạn chế
Bài mô tả, không có kiểm định thống kê chi tiết; tần suất tuần/quý; không bàn về cổ phiếu Úc trực tiếp.

## Liên quan tới dự án
- Covariate **AUD** và **giá quặng sắt/ICP** không có quan hệ cố định với nhau và với rủi ro toàn cầu → nên đưa vào mô hình như **hệ số thay đổi theo thời gian** (đúng tinh thần Bayes online).
- Phân biệt cú sốc **cung tạm thời** vs **cầu bền vững** của quặng sắt (2019 vs 2020) gợi ý: tín hiệu quặng sắt cho cổ phiếu tài nguyên có thể mạnh/yếu theo regime.
- AUD, S&P 500 và ASX cùng phản ánh "risk sentiment" → nguy cơ đa cộng tuyến giữa covariate; cần prior/regularization (vd. shrinkage prior) trong hồi quy Bayes.
- Nguồn dữ liệu: RBA statistical tables — F11 (tỷ giá), I2 (chỉ số giá hàng hóa ICP), F2 (lợi suất trái phiếu) — miễn phí, chính thức.
