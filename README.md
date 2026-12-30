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

| Thành phần | Công nghệ |
|---|---|
| Ngôn ngữ | Python 3 (đã kiểm thử Python 3.11.16) |
| Thư viện | Chỉ thư viện chuẩn: `dataclasses`, `itertools`, `typing` |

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

| Triệu chứng | Cách xử lý |
|---|---|
| `AssertionError` khi chạy | Chạy lại đúng từ thư mục `lab6_quorum_gifford`, không copy lẻ `run_demo.py` sang chỗ khác |
| Lỗi tiếng Việt trên PowerShell | `chcp 65001` |
| Không thấy `trace_output.log` mới | `run_demo.py` ghi file vào thư mục hiện tại — phải `cd` vào `lab6_quorum_gifford` trước khi chạy |

## 11. Kết quả thực thi và ảnh chụp màn hình

Kết quả thật ngày 30/12/2026 (trích):

```text
Cấu hình: Cân bằng (đa số)  [N=5, NR=3, NW=3]
  (1) NR + NW > N      : 3 + 3 = 6 > 5  -> ĐÚNG
  (2) NW > N/2         : 2*3 = 6 > 5  -> ĐÚNG
  Kết luận             : HỢP LỆ  (mong đợi: HỢP LỆ)
  Giao nhỏ nhất giữa 1 tập đọc và 1 tập ghi: 1 nút
  Chịu lỗi tối đa      : đọc 2 nút, ghi 2 nút
  Kiểm chứng liệt kê   : 10 tập đọc, 10 tập ghi
    - Mọi cặp ghi-ghi giao nhau (100 cặp): CÓ
    - Mọi cặp đọc-ghi giao nhau (100 cặp): CÓ
...
  (b) N=5, NR=3, NW=2 (NW = N/2, không phải đa số):
      Writer A ghi 'A' vào {1,2}; Writer B ghi 'B' vào {4,5} (cùng version 1).
      Đọc từ {1,2,3} -> 'A'; đọc từ {3,4,5} -> 'B'.
      => HAI NHÁNH GHI MÂU THUẪN: không có giá trị đúng duy nhất.
[HOÀN TẤT] Đã lưu log vào trace_output.log
```

**Bảng cấu hình kiểm thử:**

| Tên | N | NR | NW | Kỳ vọng | Ghi chú |
|---|---|---|---|---|---|
| Cân bằng (đa số) | 5 | 3 | 3 | Hợp lệ | Đọc/ghi đều chịu 2 lỗi |
| Đọc nhiều (NR nhỏ, NW lớn) | 5 | 2 | 4 | Hợp lệ | Đọc chịu 3 lỗi, ghi chịu 1 lỗi |
| Đọc rất nhiều (NR = 1) | 5 | 1 | 5 | Hợp lệ | Đọc chịu 4 lỗi, ghi chịu 0 lỗi |
| Ghi nhiều (NW nhỏ nhất, NR lớn) | 5 | 4 | 3 | Hợp lệ | Ghi chịu 2 lỗi, đọc chịu 1 lỗi |
| Cụm nhỏ N = 3 | 3 | 2 | 2 | Hợp lệ | Chịu 1 lỗi |
| SAI: NR + NW = N | 5 | 2 | 3 | Không hợp lệ | Tập đọc và tập ghi có thể rời nhau |
| SAI: NW = N/2 | 5 | 4 | 2 | Không hợp lệ | NW không phải đa số |
| SAI: N = 4, NR + NW = N | 4 | 1 | 3 | Không hợp lệ | 1 + 3 = 4 không lớn hơn 4 |

**Đánh đổi chính:** đọc nhiều (`NR` nhỏ) → đọc nhanh, chịu nhiều lỗi đọc nhưng `NW` phải lớn gần `N`; ghi nhiều (`NW` = đa số nhỏ nhất) → ghi chịu lỗi tốt hơn nhưng `NR` phải lớn; cân bằng `NR = NW = đa số` cho độ chịu lỗi tốt nhất cả hai phía.

### Ảnh chụp màn hình

> **Chưa có ảnh thực tế trong repo.** Cần tự chụp rồi lưu vào `screenshots/`; sau đó thay ghi chú bằng `![mô tả](screenshots/tên-ảnh.png)`.

| Tệp cần chụp | Nội dung bắt buộc phải thấy |
|---|---|
| `screenshots/quorum-validation.png` | Terminal chạy `python run_demo.py`: phần 1 với cấu hình hợp lệ và không hợp lệ (`NR + NW > N`, `NW > N/2 -> ĐÚNG/SAI`, `Kết luận: HỢP LỆ/KHÔNG HỢP LỆ`) |
| `screenshots/kv-read-write.png` | Phần mô phỏng Key-Value: kịch bản read-heavy / write-heavy và kết quả `put`/`get` các version |
| `screenshots/node-failure.png` | Phần sự cố node (kill f nút, `ACK >= NW`…) và/hoặc cảnh báo `HAI NHÁNH GHI MÂU THUẪN` |

## 12. Sản phẩm cần nộp

| Tệp | Vai trò |
|---|---|
| `quorum_validator.py` | Kiểm tra bất đẳng thức, liệt kê tập quorum, mô phỏng lỗi dạng bảng |
| `kv_cluster.py` | Mô phỏng KV cluster: `Replica`, `put`, `get`, kịch bản read-heavy/write-heavy, sự cố node thật |
| `run_demo.py` | Chạy toàn bộ, in console, ghi `trace_output.log` (có assert) |
| `trace_output.log` | Kết quả lần chạy thực tế |
| `DESIGN_REPORT.md` | Giải thích đánh đổi cấu hình đọc/ghi |
| `run_demo.bat` | Chạy nhanh trên Windows |
| `screenshots/` | Ảnh minh chứng (cần bổ sung) |

## 13. Tiêu chí đánh giá

| Tiêu chí | Trọng số | Bằng chứng |
|---|---:|---|
| Gifford Quorum Inequality Validation | 45% | `validate_basic`, `verify_by_enumeration`, 8 cấu hình gồm 3 cấu hình sai, assert trong `run_demo.py` |
| Read/Write Configuration Tests | 35% | `kv_cluster.py`: put/get theo NW/NR, read-heavy, write-heavy, sự cố node, vi phạm cấu hình sai |
| Documentation & Trace Output | 20% | `trace_output.log`, `DESIGN_REPORT.md`, README này |

## 14. Ghi chú về tính khớp giữa đề và bài làm

- Đề gợi ý Python, Java hoặc Go — bài làm **Python 3** thuần.
- Đã kiểm thử: `python run_demo.py` exit 0 ngày 30/12/2026.
