# Truong, Veeraraghavan & Nguyen (2007) — Delayed Price Discovery and Momentum Strategies: Evidence from Vietnam

- **Trích dẫn**: Truong, C., Veeraraghavan, M., & Nguyen, M. T. T. (2007). *Delayed Price Discovery and Momentum Strategies: Evidence from Vietnam*. Working paper (Rutgers PBFEAM conference 2007; SSRN 983832). Bản xuất bản chính thức (nếu có): chưa xác minh.
- **Link**: http://centerforpbbefr.rutgers.edu/2007/Papers/092-VIETNAM_MOMENTUM.pdf — file: `papers/vietnam/vn_momentum_delayed_price_discovery_2007.pdf`
- **Mức đọc**: đọc kỹ phần 1–4 (intro, bối cảnh, dữ liệu, kết quả momentum, volume, price limit, mùa vụ); lướt phần decomposition.

## Câu hỏi
Momentum ngắn hạn (1–20 ngày) có lời ở HOSE không? Volume và price limit đóng vai trò gì?

## Dữ liệu & giai đoạn
HOSE (HOSTC), 8/2000–11/2006; 7→63 mã; return log ngày. Thời kỳ biên độ ±5% (HOSE) / ±10% (HNX), khớp lệnh định kỳ; trước 1/3/2002 giao dịch cách ngày.

## Phương pháp
Danh mục quintile theo return F ngày (F, H = 1..20), equal-weight, overlapping (Jegadeesh–Titman), có/không bỏ 1 ngày giữa F và H; double-sort theo turnover; phân tích riêng cổ phiếu chạm trần/sàn; CAPM alpha; phân rã Lo–MacKinlay / Jegadeesh–Titman (1995).

## Kết quả chính (số liệu)
- F=1,H=1 (không skip): momentum 2,99%/tuần chuẩn hóa; skip 1 ngày: 1,17% (vẫn sig 1%). Lợi nhuận giảm khi H > 5 ngày → "momentum ngắn, nên ≤ 5 ngày". Phần lớn lợi nhuận đến từ **winner** (chân long).
- Volume: cổ phiếu turnover cao có momentum mạnh hơn; F=H=10: V3 hơn V1 1,4%/kỳ.
- **Price limit**: 591/1.426 ngày có ít nhất 1 mã chạm biên. Cổ phiếu chạm trần tăng tiếp **+1,18%** ngày kế tiếp, chạm sàn giảm tiếp −0,43%; momentum 2,7% trong 5 ngày, 60% thực hiện ở ngày 1. Không có continuity ở cổ phiếu không chạm biên. Turnover tăng mạnh ngày 1 rồi giảm → **mất cân bằng lệnh, price limit cản trở thanh khoản, trì hoãn price discovery**.
- Mùa vụ: momentum mạnh nhất tháng 1–2 (Tết).
- Tác giả tự thừa nhận: phí giao dịch của NĐT cá nhân có thể xóa lợi nhuận; thanh khoản nhỏ.

## Hạn chế
Mẫu rất nhỏ (≤63 mã), thời kỳ cổ xưa (5%, khớp định kỳ, chưa có T+2 hiện đại); chiến lược long-short (không khả thi ở VN); không tính phí; không xử lý vấn đề **không mua được ở giá trần** (lệnh mua dư tại trần) → lợi nhuận "+1,18% sau chạm trần" phần lớn không khai thác được.

## Liên quan dự án
- Bằng chứng gốc cho **magnet/continuation sau chạm biên** và **censoring**: return thật bị "trải" sang ngày sau → autocorrelation dương giả tạo trong dữ liệu ngày. Mô hình regime/particle filter phải coi return chạm biên là quan sát censored, không phải giá trị thật.
- Quy tắc backtest: tín hiệu mua tại close = trần → không khớp.
- Gợi ý biến trạng thái: tỉ lệ mã chạm trần/sàn trong ngày (breadth of limit hits) là chỉ báo regime "nóng/hoảng loạn".
