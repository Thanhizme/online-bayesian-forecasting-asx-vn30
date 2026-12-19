# Pitt & Shephard (1999) — Auxiliary Particle Filter (APF)

- **Trích dẫn chính:** Pitt, M. K. & Shephard, N. (1999). Filtering via simulation: Auxiliary particle filters. *Journal of the American Statistical Association* 94(446), 590–599. DOI: 10.1080/01621459.1999.10474153 — **chưa truy cập** (paywall; bản scan Harvard không tải được) → `manual_download/online_bayes.md`.
- **Đã đọc thay thế:** Pitt, M. K. & Shephard, N. "Auxiliary variable based particle filters", chương chuẩn bị cho *Sequential Monte Carlo Methods in Practice* (Doucet, de Freitas & Gordon eds., 2001), bản Nuffield College WP 1999: https://www.nuffield.ox.ac.uk/economics/Papers/1999/w13/pittshephard.pdf — lưu tại `papers/online_bayes/pitt_shephard_1999_aux_chapter.pdf`.
- **Mức đọc:** lướt (text trích xuất bị lỗi font ở nhiều chỗ): giới thiệu, cấu trúc, kết luận. Nội dung kỹ thuật APF được đọc đầy đủ qua Doucet & Johansen (2011, Mục 4.2) và Carvalho et al. (2010, Mục 2).

## Ý tưởng chính
SIR (Gordon–Salmond–Smith) **không robust với outlier** vì hai lý do: (1) hiệu quả lấy mẫu kém — particle được đề xuất "mù" từ động học trạng thái, khi quan sát nằm ở đuôi thì hầu hết particle có trọng số ~0; (2) mật độ dự báo thực nghiệm (hỗn hợp rời rạc) không tin cậy ở đuôi. APF đưa **biến phụ (chỉ số particle cha)** vào để **chọn particle cha dựa trên quan sát kế tiếp** (look-ahead): resample với trọng số `w_i · p̂(y_{t+1} | µ_{t+1}^i)` (µ là dự báo điểm của trạng thái), rồi propagate và hiệu chỉnh trọng số `p(y_{t+1} | x_{t+1}) / p̂(y_{t+1} | µ_{t+1}^i)`. Khi "fully adapted" (lấy mẫu được từ `p(x_{t+1} | x_t, y_{t+1})`), hiệu quả tăng lớn. Chương sách còn bàn fixed-lag filtering (giải quyết một phần vấn đề 2) và stratified sampling; ví dụ SV với M = R = 2.500.

## Lưu ý thực hành
Doucet & Johansen (2011) cảnh báo: dùng `g(y | µ(x))` (điểm ước lượng) làm xấp xỉ predictive có thể khiến trọng số hiệu chỉnh không bị chặn → nên dùng xấp xỉ **đuôi dày hơn** (vd. Student-t) — quan trọng với returns ngày có ngày sốc.

## Áp dụng cho trading dữ liệu ngày VN/Úc
APF là lựa chọn mặc định cho SV/MSSV với returns đuôi dày (ngày COVID 3/2020, ngày giảm sàn VN). Particle Learning và Liu–West đều xây trên khung "resample → propagate" của APF.

## Kiến thức tiên quyết
SIR/bootstrap PF, importance sampling.

## Code
`particles` (AuxiliaryPF / `particles.SMC` với `auxiliary` option — theo PyPI "bootstrap, guided, and auxiliary particle filters").
