# Việt Nam

Dữ liệu chung: [data.py](data.py), VN30 ghép từ CafeF, VCI và DNSE (xem README của VN-A). Đối chiếu với LSEG (đến 2023): khớp 99,7% giá đóng cửa, xem `data/raw/LSEG/clean/DATA_NOTES.md` (không commit).

| Thư mục | Phương pháp | Trạng thái |
|---|---|---|
| [method1_bayes_forgetting](method1_bayes_forgetting/README.md) | VN-A: lặp lại AU-A trên VN30 (đăng ký trước) | Dev xong; holdout khóa (tag `pre-holdout-vn-a`), mở không trước 20/12/2026 |
| [method2_bocpd_vs_jump](method2_bocpd_vs_jump/README.md) | VN-C: BOCPD bền vững so với jump model | Dev xong; holdout khóa (tag `pre-holdout-vn-c`, freeze 30/11/2026); cách mở: [holdout/README.md](method2_bocpd_vs_jump/holdout/README.md) |
| [method3_price_limit_sv](method3_price_limit_sv/README.md) | VN-B: SV có giá ẩn và biên độ giá | Chưa làm (cần giá từng mã có trần/sàn, ví dụ FiinPro) |
| [method4_combined_a_c](method4_combined_a_c/PLAN.md) | VN-AC: ghép VN-A và VN-C | Đã bỏ; gộp thành bảng mô tả trong holdout VN-C (phương án D) |

**Thứ tự mở holdout** (chỉ khi Thanh yêu cầu): VN-A bước 1 → VN-C `vnc_forecast` → VN-C `vnc_statistics` → các bước còn lại của VN-A.

Không di chuyển hay sửa file trong `method1_bayes_forgetting/`, `method2_bocpd_vs_jump/`, `data.py` cho đến khi mở xong holdout: hai khóa kiểm tra đường dẫn và mã băm.
