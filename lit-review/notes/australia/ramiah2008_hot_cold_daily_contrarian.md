# Ramiah, Mugwagwa & Naughton (2008) — Hot and Cold Strategies: Australian Evidence

- **Trích dẫn:** Ramiah, V., Mugwagwa, T., & Naughton, T. (2008). *Hot and Cold Strategies: Australian Evidence.* Paper presented at the EFMA Annual Meeting, Athens, 2008 (RMIT University). Conference paper — chưa xác minh có bản đăng tạp chí.
- **Link:** https://www.efmaefm.org/0EFMAMEETINGS/EFMA%20ANNUAL%20MEETINGS/2008-Athens/papers/366.pdf ; local `lit-review/papers/australia/efma2008_366.pdf`
- **Mức đọc:** Abstract, dữ liệu/phương pháp, phần thảo luận chi phí, kết luận.

## Câu hỏi
Chiến lược contrarian/momentum **tần suất ngày** dựa trên danh sách "hot/cold" cổ phiếu ASX có lãi không, khi tính đến hạn chế bán khống của ASX? Khối lượng giao dịch có vai trò gì?

## Dữ liệu & giai đoạn
- Datastream, return index ngày (đã điều chỉnh cổ tức/thay đổi vốn), khối lượng, số cổ phiếu; **27/07/2001–27/03/2006**; **1.582 cổ phiếu** ASX.
- **Danh sách cổ phiếu được phép bán khống ("approved list")** của ASX 02/07/2001–27/03/2006 (do ASX cung cấp). Quy định thời đó (theo bài): cổ phiếu thanh khoản, ≥ 50 triệu cổ phiếu; tối đa 10% số cổ phiếu phát hành được bán khống; báo cáo vị thế ròng hằng ngày; không short khi đang bị chào mua thâu tóm; **cấm short ở giá thấp hơn giá khớp gần nhất** (tick rule) — quy định lịch sử, không phải hiện hành.

## Phương pháp
- Mỗi ngày xếp hạng theo lợi suất ngày trước; top-10 winner/loser; nắm giữ K = 1, 5, 20, 60, 90, 260 ngày (danh mục chồng lấn); phiên bản "restricted" chỉ short mã trong approved list; phân nhóm theo turnover. Không trừ chi phí giao dịch.

## Kết quả chính
- Contrarian (mua 10 loser, bán 10 winner) đạt tới **6,54%/ngày** (không hạn chế short) và **4,71%/ngày** khi áp hạn chế short; momentum ngắn hạn lỗ.
- Danh mục loser cực đoan chủ yếu là **cổ phiếu khối lượng thấp**; có "hiệu ứng tháng 4", không có hiệu ứng ngày trong tuần.

## Hạn chế (quan trọng)
- Con số 6,54%/ngày gần như chắc chắn là **ảo ảnh vi cấu trúc**: bid-ask bounce, giá đóng cửa cũ của mã ít giao dịch, mã penny (tick lớn tương đối), không thể khớp ở giá đóng cửa; tác giả thừa nhận nghiên cứu trước (Lee et al. 2003; Lo & Coggins 2006) cho thấy lợi nhuận contrarian ngắn hạn biến mất sau chi phí.
- Không trừ chi phí, không lọc thanh khoản/giá.

## Liên quan tới dự án
- **Bài học cảnh báo cho backtest dữ liệu ngày ở Úc**: phải (1) lọc universe thanh khoản (ASX200/large caps), (2) tính spread/phí, (3) khớp lệnh ở giá ngày sau, (4) cẩn thận giá đóng cửa của mã không giao dịch (yfinance điền giá cũ). Bất kỳ kết quả nào trông như thế này là dấu hiệu lỗi.
- Ghi chú lịch sử: hạn chế short theo "approved list" là quy định cũ; khung hiện hành là cấm naked short (s1020B) + báo cáo (RG 196).
