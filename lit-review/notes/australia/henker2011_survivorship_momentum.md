# Henker, Henker & Huynh (2011) — Survivorship bias and alternative explanations of momentum effect

- **Trích dẫn:** Henker, J., Henker, T., & Huynh, T. D. (2011). *Survivorship bias and alternative explanations of momentum effect.* Proceedings of the 2011 FMA Annual Meeting (pp. 1–43). Bond University Research Repository (CC BY-NC-ND).
- **Link:** https://pure.bond.edu.au/ws/files/27740886/Survivorship_Bias_and_Alternative_Explanations_of_Momentum_Effect.pdf
- **File local:** `lit-review/papers/australia/bond_survivorship_momentum.pdf`
- **Mức đọc:** Đọc kỹ phần tổng quan tài liệu Úc, dữ liệu, phương pháp, kết quả chính (tables 2, 6), chi phí giao dịch. Lưu ý: bản PDF trích văn bản bị lệch font ở chữ số; các con số dưới đây đã giải mã thủ công (p=0, r=1, s=2, t=3, u=4, v=5, w=6, x=7, y=8, z=9) và đã kiểm tra chéo bằng ngữ cảnh (vd. mã bưu chính QLD 4229, năm Jegadeesh–Titman 1993). Một số số liệu nhỏ nên đối chiếu lại với PDF gốc.
- **Loại:** Working/conference paper (chưa phải bài tạp chí peer-reviewed — ghi rõ khi trích dẫn).

## Câu hỏi nghiên cứu
Momentum ở thị trường Úc có thật không, hay là sản phẩm của **look-ahead/survivorship bias** do cách chọn mẫu (xóa cổ phiếu bị hủy niêm yết/thâu tóm trong kỳ nắm giữ = "perfect foresight")? Fama–French 3 nhân tố có giải thích được lợi suất momentum ở Úc không?

## Dữ liệu & giai đoạn
- Dữ liệu thị trường: CRIF (UNSW, Centre for Research in Finance), lợi suất đã điều chỉnh split, cổ tức cổ phiếu, rights issue…; dữ liệu kế toán: Aspect Huntley DataLink (1993–2008).
- Universe momentum: **300 cổ phiếu lớn nhất ASX** (cập nhật danh sách hàng tháng, gồm cả cổ phiếu "sống" và "chết", ~1.740 mã từng lọt top-300), **01/1977–12/2008** (16 năm trước và 16 năm sau Jegadeesh–Titman 1993). Lý do: phần lớn cổ phiếu ASX nhỏ, kém thanh khoản; top-300 ≈ loại cổ phiếu giá < 1 AUD (~67% universe CRIF).
- Giá trị thiếu: thay bằng lợi suất 0 (giống cách ASX/CRIF làm chỉ số).
- Nhân tố FF3 tự dựng cho Úc (1993–2008), phân loại B/M theo **cuối năm tài chính Úc (tháng 6)**.

## Phương pháp
- Jegadeesh–Titman: xếp hạng theo lợi suất J tháng, **quintile** (do chỉ 300 mã), winner–loser equally-weighted, **skip 1 tháng**, **danh mục chồng lấn (overlapping)**; chiến lược chính 6/1/6.
- So sánh mẫu "perfect foresight" (xóa mã không sống sót suốt kỳ nắm giữ — như Demir et al. 2004, Galariotis 2010) với mẫu "practical" (giữ mã bị hủy niêm yết).
- Hồi quy CAPM, 2 nhân tố, FF3; điều chỉnh chi phí giao dịch theo ước lượng của Comerton-Forde et al. (2005, 2006).

## Kết quả chính (kèm số)
- Khi áp dụng look-ahead (giả định biết trước hủy niêm yết), tác giả **tái tạo được** lợi suất momentum dương có ý nghĩa như các nghiên cứu trước; khi bỏ giả định đó, **momentum không còn hiện diện** trong giai đoạn gần (abstract: "has not been present in Australian market since late **1970s**" — giải mã font cho "1970s", khớp với cách các nguồn thứ cấp trích abstract này).
- Giai đoạn sau JT (1993–2008), chiến lược 6/1/6 "practical": lợi suất thô ≈ **−0,75%/tháng**; alpha CAPM ≈ **−0,71%/tháng** (có ý nghĩa 1%); FF3 giải thích được winner và loser riêng lẻ (alpha không ý nghĩa) nhưng **không** giải thích được chênh lệch momentum (alpha vẫn âm, có ý nghĩa).
- Loser nhạy với SMB và HML hơn winner (loser "rủi ro" hơn).
- Robust với: danh mục value-weighted, xếp hạng theo lợi suất tích lũy, trung bình hình học.
- **Chi phí giao dịch thực tế ở Úc được trích:** Comerton-Forde et al. (2005), dữ liệu tổ chức: chi phí thực thi **mua 0,34%, bán 0,16%** (cổ phiếu lớn, gồm phí môi giới + price impact); Comerton-Forde et al. (2006), quỹ small-cap: **khứ hồi ≈ 1,09%**.

## Tổng quan tài liệu Úc được tóm tắt trong bài (hữu ích)
- Hurn & Pavlov (2003): 200 mã lớn, 12/1973–12/1998, momentum 6/0/6–6/0/12 ≈ 0,6%–2,7%/tháng; mất ý nghĩa khi nắm giữ > 12 tháng.
- Demir, Muthuswamy & Walter (2004): dữ liệu ngày, All Ords + mã được phép bán khống, 7/1990s–7/2001 (đọc là 1996?—cần kiểm tra), lợi suất rất cao (tốt nhất ~5,3%/tháng); với mã được phép short ~1,76%/tháng; momentum mạnh hơn ở mã nhỏ.
- Durand et al. (2006a): toàn bộ ASX 1980–2001 → momentum **không** có ý nghĩa, một số chiến lược lỗ.
- Brailsford & O'Brien (2008): CRIF 1979–2005, equal-weight không có momentum; value-weight ≈ 2,69%/tháng chủ yếu từ phía loser; momentum chỉ có ở top-50 và 51–200, mất ở mã ngoài top-500.
- Bettman, Maher & Sault (2009): khớp size & B/M 1990–2007, ~17,8%/năm, robust với hạn chế short và spread.
- Galariotis (2010): S&P/ASX 200, 2000–2007, FF3 giải thích được 6/0/6 (mẫu nhỏ ~439 công ty).

## Hạn chế
- Conference paper; lỗi font khiến một số số liệu cần kiểm tra lại với PDF.
- Chỉ đến 2008; không xét momentum crash, không xét dữ liệu sau GFC.
- Imputation lợi suất 0 cho tháng thiếu có thể làm giảm phương sai.

## Liên quan tới dự án
- **Bài học thiết kế backtest quan trọng nhất cho Úc:** phải dùng **danh sách thành phần lịch sử (point-in-time)** và giữ cổ phiếu bị hủy niêm yết/thâu tóm; dùng yfinance với danh sách ASX200 hiện tại sẽ tạo đúng loại "perfect foresight" mà bài này chỉ ra là có thể *tạo ra* momentum giả.
- Kết quả "momentum chủ yếu ở mã lớn" + "không robust" → nếu dự án làm momentum/trend ở Úc, nên coi là giả thuyết cần kiểm định, không phải giả định.
- Con số chi phí thực thi tổ chức (0,34% mua/0,16% bán; 1,09% khứ hồi small-cap) là mốc tham chiếu cho giả định phí/trượt giá.
- Câu hỏi mở: momentum Úc có phụ thuộc regime (vd. sau GFC, Tan & Cheng 2019 thấy mạnh hơn)? → phù hợp mô hình Bayes online với tham số thay đổi theo thời gian.
