# Ảnh minh chứng — LAB 06

Thư mục này đang **trống** (chưa có ảnh thực tế). Chụp trên máy của bạn rồi lưu đúng tên dưới đây.

| Tệp | Cách chụp | Phải thấy gì |
|---|---|---|
| `quorum-validation.png` | Chạy `python run_demo.py`; chụp phần PHẦN 1 (bất đẳng thức) | Với vài cấu hình: `(1) NR + NW > N : ... -> ĐÚNG`, `(2) NW > N/2 : ... -> ĐÚNG`, `Kết luận : HỢP LỆ`; và một cấu hình sai `-> SAI / KHÔNG HỢP LỆ` |
| `kv-read-write.png` | Cùng lần chạy, cuộn xuống phần mô phỏng Key-Value; chụp kịch bản read-heavy / write-heavy | Dòng `put`/`get` với version và kết quả `get` trả đúng giá trị vừa ghi (hoặc nhãn `read-heavy`, `write-heavy`) |
| `node-failure.png` | Cuộn tiếp phần sự cố node; chụp | Dòng kill f nút, `ACK ... >= NW`, `get` trả bản mới nhất; và/hoặc `HAI NHÁNH GHI MÂU THUẪN` |

## Cách chụp nhanh trên Windows

1. `Win + Shift + S` → chọn vùng → lưu vào thư mục này với tên đúng bảng trên.
2. Vì output dài, có thể chụp 3 ảnh ở 3 đoạn khác nhau của cùng một lần chạy (hoặc `python run_demo.py | Tee-Object out.txt` rồi mở `out.txt` chụp).
3. Sau khi có ảnh: mở `../README.md`, mục 11, thay ghi chú bằng `![mô tả](screenshots/quorum-validation.png)` v.v.

Không dùng ảnh từ Internet hoặc ảnh dựng lại từ kết quả không chạy.
