# LAB 06 — Quorum-Based Key-Value Store (Voting Rules / Gifford Quorum)

## 1. Thông tin trường, khoa và sinh viên

- **Khoa:** Công nghệ Thông tin 2
- **Trường:** Học viện Công nghệ Bưu chính Viễn thông – Phân viện Thành phố Hồ Chí Minh
- **Mã sinh viên:** N23DCCN059
- **Họ và tên:** Lê Bá Thuần
- **Email:** n23dccn059@student.ptithcm.edu.vn

## 2. Thông tin học phần

- **Mã học phần:** INT1405
- **Tên học phần:** Hệ thống Phân tán (Distributed Systems)

## 3. Bài giảng

Lecture 06 – Consistency and Replication.

> Lưu ý: một số bản slide cũ hoặc tài liệu thực hành có thể xếp nội dung liên quan với Consistency Protocols ở Lecture 08.

## 4. Chương sách

Tanenbaum & van Steen – Chapter 7 (Sections 7.1–7.5).

## 5. Chủ đề kiến thức

Tính nhất quán, nhân bản dữ liệu và giao thức biểu quyết Quorum của Gifford.

## 6. Mô tả bài tập được giao

Triển khai và kiểm chứng các bất đẳng thức Quorum của Gifford trong hệ thống lưu trữ khóa – giá trị phân tán.

Kiểm tra hai điều kiện:

- `NR + NW > N`
- `NW > N/2`

Trong đó: `N` – tổng số bản sao; `NR` – số bản sao tham gia đọc; `NW` – số bản sao tham gia ghi.

Thực hiện kiểm thử các cấu hình đọc và ghi khác nhau, bao gồm Read-heavy và Write-heavy, cùng các tình huống lỗi node.

**Sản phẩm cần nộp:** script kiểm tra Quorum; các trường hợp kiểm thử đọc/ghi; kết quả Console.

**Rubric:**

- Gifford Quorum Inequality Validation: 45%.
- Read/Write Configuration Tests: 35%.
- Documentation & Trace Output: 20%.

## 7. Mục tiêu bài tập

- Kiểm chứng bằng máy hai bất đẳng thức Gifford cho từng cấu hình (công thức + liệt kê toàn bộ tập quorum để đối chiếu).
- Mô phỏng **hệ thống Key-Value thật** gồm `N` replica: `put` ghi vào `NW` nút, `get` đọc từ `NR` nút và chọn bản ghi có `version` lớn nhất.
- Chạy các kịch bản **read-heavy**, **write-heavy**, **balanced** và **sự cố node thật** (kill dần 0..N nút rồi thực sự gọi `put`/`get`).
- Chứng minh sự nguy hiểm của cấu hình sai: `NR + NW = N` → đọc trượt bản mới (stale read); `NW ≤ N/2` → hai nhánh ghi mâu thuẫn.

## 8. Công nghệ sử dụng

| Thành phần | Công nghệ                                                |
| ---------- | -------------------------------------------------------- |
| Ngôn ngữ   | Python 3 (đã kiểm thử Python 3.11.16)                    |
| Thư viện   | Chỉ thư viện chuẩn: `dataclasses`, `itertools`, `typing` |

**Cấu trúc mô phỏng:**

- `quorum_validator.py`: `validate_basic` (công thức), `verify_by_enumeration` (liệt kê mọi cặp tập đọc/ghi), `simulate_failures` (bảng f nút chết).
- `kv_cluster.py`: `Replica` (store `key -> (version, value)`), `put` (ghi `NW` nút, thành công khi ACK ≥ NW), `get` (đọc `NR` nút, trả giá trị có version lớn nhất); nút chết không nhận ghi/không trả lời đọc; các kịch bản read-heavy / write-heavy / lỗi node / vi phạm cấu hình sai.
- `run_demo.py`: chạy tất cả, in bảng console, ghi `trace_output.log`.

## 9. Hướng dẫn cài đặt môi trường

1. Cài Python 3; kiểm tra `python --version`.
2. Không cần `pip install` gì (không dùng thư viện ngoài).
3. Nếu dùng venv môn:

   ```powershell
   cd D:\HocPhan_2026-2027\CacHeThongPhanTan
   .\.venv\Scripts\Activate.ps1
   ```

## 10. Hướng dẫn thực thi chương trình

```powershell
cd D:\HocPhan_2026-2027\CacHeThongPhanTan\baiTap\lab6_quorum_gifford

# Chạy toàn bộ kiểm chứng, in console và ghi trace_output.log
python run_demo.py
```

- Chạy nhanh: nhấp đúp `run_demo.bat`.

**Kết quả mong đợi khi thành công:**

- Phần 1: với từng cấu hình in `(1) NR + NW > N : ... -> ĐÚNG/SAI`, `(2) NW > N/2 : ... -> ĐÚNG/SAI`, `Kết luận : HỢP LỆ / KHÔNG HỢP LỆ`, giao nhỏ nhất, số lỗi chịu được, danh sách tập đọc/tập ghi.
- Phần 2: kết quả kiểm chứng liệt kê (với N=5, 10 tập đọc × 10 tập ghi = 100 cặp, tất cả giao nhau).
- Phần 3: các tình huống lỗi node cụ thể (kịch bản read-heavy, write-heavy, balanced; khi vi phạm in `HAI NHÁNH GHI MÂU THUẪN`).
- Phần 4: kết luận về sự đánh đổi; dòng cuối `[HOÀN TẤT] Đã lưu log vào trace_output.log`; exit code 0 (các `assert` đều pass).

**Lỗi thường gặp:**

| Triệu chứng                       | Cách xử lý                                                                                       |
| --------------------------------- | ------------------------------------------------------------------------------------------------ |
| `AssertionError` khi chạy         | Chạy lại đúng từ thư mục `lab6_quorum_gifford`, không copy lẻ `run_demo.py` sang chỗ khác        |
| Lỗi tiếng Việt trên PowerShell    | `chcp 65001`                                                                                     |
| Không thấy `trace_output.log` mới | `run_demo.py` ghi file vào thư mục hiện tại — phải `cd` vào `lab6_quorum_gifford` trước khi chạy |

## 11. Kết quả thực thi và ảnh chụp màn hình

Chương trình đã chạy thật trên máy (Python 3.11, Windows 11), ảnh chụp nằm trong `screenshots/`:

| Ảnh | Chạy lệnh gì | Kết quả thấy trong ảnh | File sinh ra |
| --- | --- | --- | --- |
| `screenshots/runDemo.png` | `python run_demo.py` | (1) Bảng kiểm tra bất đẳng thức Gifford trên cụm Key-Value N=5: các bộ (NW, NR, N) = (5,1,5), (3,3,5), (1,5,5), (4,2,5)... đều `OK` kèm kết luận "Thực tế: đọc chịu ⟨số⟩ lần ghi, ghi chịu ⟨số⟩ lần đọc"; (2) phần **7. VI PHẠM CỦA THIẾT KẾ KHÔNG AN TOÀN**: (a) N=5, NR=2, NW=3 (NR+NW=5 = N) → đọc trả bản ghi cũ nhất `'OLD'` (version 1) dù bản mới ('NEW', version 2) đã ghi xong → **"ĐỌC TRƯỢT BẢN MỚI (stale read)"**; (b) N=3, NR=1, NW=2 (NW không phải đa số) → trả về hai giá trị đồng thuận khác nhau 'A' và 'B' → **"HAI NGHIÊM TRỌNG"** không đảm bảo đồng thuận | `trace_output.log` |

- Nếu chạy lại: `python run_demo.py` tự động ghi đè `trace_output.log` trong thư mục hiện tại.

## 12. Dữ liệu mẫu, file sinh ra và kết quả kiểm tra

Đã chạy lại khi hoàn thiện: `python run_demo.py` → PASS, ghi `trace_output.log`. **Lưu ý: lab này không có file test riêng** — `run_demo.py` tự chứa các ca kiểm tra bất đẳng thức và in kết quả.

| File | Dữ liệu mẫu | Sinh ra khi chạy | Có trên GitHub |
| --- | --- | --- | --- |
| `run_demo.py` | (1) Bảng tham số cố định (NW, NR, N) trên cụm N=5 node; (2) ca vi phạm cố định: ghi `"k"="OLD"` (v1) vào node 3,4,5 và `"k"="NEW"` (v2) vào node 1,2,3 với N=5, NR=2, NW=3 → đọc trượt bản mới; cụm N=3 ghi `"k"="A"` (v1) vào {1,2} và `"B"` (v1) vào {4,5} với NW=2 (không đa số) → 2 giá trị đồng thuận khác nhau | Tự ghi `trace_output.log` | Có |
| `kv_cluster.py`, `quorum_validator.py` | Cụm Key-Value mô phỏng hoàn toàn trong bộ nhớ (mỗi node 1 dict, bản ghi có value + version + timestamp), không kết nối DB/socket | — | Có |
| `trace_output.log` | — | Toàn bộ log lần chạy thật | Có |
