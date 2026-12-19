# Tan & Cheng (2019) — Industry- and liquidity-based momentum in Australian equities

- **Trích dẫn:** Tan, Y. M., & Cheng, F. F. (2019). Industry- and liquidity-based momentum in Australian equities. *Financial Innovation*, 5(1), 1–18. https://doi.org/10.1186/s40854-019-0155-z (open access, SpringerOpen).
- **Link:** https://link.springer.com/article/10.1186/s40854-019-0155-z (PDF bị chặn bởi bot-challenge; đã đọc bản HTML qua trình duyệt).
- **Mức đọc:** Đọc toàn văn HTML (giới thiệu, tổng quan, dữ liệu/phương pháp, kết quả, kết luận). Bảng số liệu chi tiết là ảnh/bảng riêng — chỉ lấy số được nêu trong văn bản.

## Câu hỏi nghiên cứu
(1) Có momentum trung hạn ở Úc giai đoạn 1995–2014 không, có ổn định qua các trạng thái thị trường (khủng hoảng châu Á 1997, GFC) không? (2) Momentum ngành (industry momentum) có mạnh hơn momentum cổ phiếu không? (3) Thanh khoản (đo bằng bid-ask spread) có dự báo lợi nhuận momentum không?

## Dữ liệu & giai đoạn
- Datastream, giá tháng **09/1995–09/2014**; thành phần All Ordinaries (≈500 công ty lớn nhất) cộng thêm mã chọn ngẫu nhiên; loại cổ phiếu nước ngoài; **không loại mã bị hủy niêm yết** (giảm survivorship bias); tháng không giao dịch để trống (không điền giá cũ). Mẫu: **772 cổ phiếu**.
- Phân ngành ICB cấp 2 (supersector); 16 danh mục ngành dùng thực tế.
- Thanh khoản: bid-ask spread; 77.223 quan sát cổ phiếu-tháng.

## Phương pháp
- Jegadeesh–Titman, J,K ∈ {3,6,9,12}, **skip 1 tháng**, danh mục chồng lấn, equal-weight, tercile/quintile.
- Industry momentum theo Moskowitz–Grinblatt (1999): quintile ngành; danh mục industry-neutral cho 4 ngành lớn (basic resources 295 công ty, oil & gas 84, industrial goods & services 82, healthcare 58).
- Liquidity: double sort spread (5 nhóm) × lợi suất quá khứ.
- Điều chỉnh rủi ro: chỉ Sharpe (không FF), lãi suất T-bill 3 tháng. **Không trừ chi phí giao dịch.**

## Kết quả chính
- Stock momentum: chiến lược tốt nhất **J3K3: 0,72%/tháng (9,05%/năm)** (tercile); quintile 0,66%/tháng; 13/16 chiến lược tercile có ý nghĩa; lợi suất giảm đơn điệu khi kỳ nắm giữ dài ra.
- Theo giai đoạn: momentum ổn định trừ giai đoạn **GFC**; **mạnh hơn sau GFC**, chủ yếu do winner.
- Industry momentum: tất cả 16 chiến lược dương có ý nghĩa; J3K3 **12,28%/năm**, J9K3 **12,47%/năm** — lớn hơn Mỹ (~5,5%) và châu Âu (~7,83%) theo các nghiên cứu được trích.
- Industry-neutral: lợi suất trung bình **−0,25%/tháng (t = −0,61)** → momentum cổ phiếu ở Úc phần lớn là **hiệu ứng ngành**.
- Liquidity: nhóm thanh khoản trung bình-cao (L4) lãi nhất **1,48%/tháng**; nhóm kém thanh khoản nhất không có momentum; không có quan hệ đơn điệu → thanh khoản không giải thích momentum.

## Hạn chế
- Không trừ chi phí, không short-sale constraint; không kiểm soát FF/size; mẫu "ngẫu nhiên" khó tái lập; dữ liệu Datastream có thể có lỗi giá cổ phiếu nhỏ.
- Industry momentum ở Úc bị chi phối bởi ngành tài nguyên (basic resources chiếm 295/772 mã) → thực chất có thể là momentum giá hàng hóa.

## Liên quan tới dự án
- Gợi ý **trạng thái thị trường (regime) điều kiện hóa momentum** (yếu trong GFC, mạnh sau GFC) → động cơ cho mô hình Bayes online/regime-switching điều chỉnh tỷ trọng tín hiệu momentum.
- Momentum ngành mạnh + tập trung ngành tài nguyên/ngân hàng → với universe large-cap, cân nhắc tín hiệu ở cấp **sector index** (S&P/ASX 200 sectors, ETF ngành) — ít cổ phiếu, chi phí thấp, hợp với dữ liệu ngày.
- Cần đối chiếu với Henker et al. (2011): kết quả momentum nhạy với cách xử lý survivorship.
