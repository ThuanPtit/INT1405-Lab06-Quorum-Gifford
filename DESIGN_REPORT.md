# Báo cáo thiết kế — Lab 06: Quorum Gifford cho hệ thống khóa–giá trị

## 1. Mục tiêu
Kiểm chứng hai bất đẳng thức Quorum của Gifford trên hệ thống khóa–giá trị có `N`
replica:
- `NR + NW > N`: tập đọc (`NR` nút) và tập ghi (`NW` nút) luôn giao nhau.
- `NW > N / 2`: mọi lần ghi chiếm đa số, nên hai lần ghi luôn giao nhau.

## 2. Cách kiểm chứng (`quorum_validator.py`)
### 2.1 Kiểm tra công thức
`validate_basic(N, NR, NW)` trả về:
- `rw_intersect = (NR + NW) > N`
- `write_majority = (2 * NW) > N` (dùng số nguyên, tương đương `NW > N/2`)
- `valid = rw_intersect and write_majority`
- `min_rw_intersection = max(0, NR + NW - N)`: số nút chung ít nhất giữa 1 tập đọc và 1 tập ghi.
- `max_read_failures = N - NR`, `max_write_failures = N - NW`.

### 2.2 Kiểm chứng bằng liệt kê
`verify_by_enumeration(N, NR, NW)` sinh mọi tập con kích thước `NR` và `NW`, rồi kiểm tra:
- Mọi cặp ghi–ghi đều giao nhau (ứng với `NW > N/2`).
- Mọi cặp đọc–ghi đều giao nhau (ứng với `NR + NW > N`).

`run_demo.py` có `assert` để bảo đảm kết quả liệt kê khớp với công thức và khớp
với kỳ vọng của từng cấu hình. Nếu lệch, chương trình dừng với lỗi.

### 2.3 Mô phỏng lỗi
`simulate_failures(N, NR, NW)` xét `f = 0..N` nút chết, còn `N - f` nút sống:
- Đọc khả dụng khi `N - f >= NR`.
- Ghi khả dụng khi `N - f >= NW`.

## 3. Kết quả kiểm thử (xem `trace_output.log`)
| Cấu hình | N, NR, NW | NR+NW | 2·NW | Hợp lệ | Chịu lỗi đọc | Chịu lỗi ghi |
|---|---|---|---|---|---|---|
| Cân bằng | 5, 3, 3 | 6 > 5 | 6 > 5 | Có | 2 | 2 |
| Đọc nhiều | 5, 2, 4 | 6 > 5 | 8 > 5 | Có | 3 | 1 |
| Đọc rất nhiều | 5, 1, 5 | 6 > 5 | 10 > 5 | Có | 4 | 0 |
| Ghi nhiều | 5, 4, 3 | 7 > 5 | 6 > 5 | Có | 1 | 2 |
| Cụm nhỏ | 3, 2, 2 | 4 > 3 | 4 > 3 | Có | 1 | 1 |
| Sai: NR+NW = N | 5, 2, 3 | 5 ≤ 5 | 6 > 5 | Không | — | — |
| Sai: NW = N/2 | 5, 4, 2 | 6 > 5 | 4 ≤ 5 | Không | — | — |
| Sai: N=4, NR+NW=N | 4, 1, 3 | 4 ≤ 4 | 6 > 4 | Không | — | — |

## 4. Đánh đổi của cấu hình Quorum
- **Đọc nhiều** (`NR` nhỏ): đọc ít nút nên nhanh và chịu nhiều lỗi đọc. Nhưng
  `NR + NW > N` buộc `NW` phải lớn (ví dụ `NR=1` kéo theo `NW=5` với `N=5`).
  Ghi phải chờ gần như toàn bộ cụm, độ trễ ghi tăng, chỉ cần 1 nút chết là không ghi được.
- **Ghi nhiều** (`NW` nhỏ nhất = đa số `> N/2`): ghi chịu được nhiều lỗi và nhanh hơn.
  Đổi lại `NR` phải lớn để giữ giao nhau (`NR=4` với `NW=3`, `N=5`), nên đọc cần
  nhiều nút hơn và chỉ chịu được 1 lỗi.
- **Cân bằng** (`NR = NW = 3`, `N = 5`): cả đọc và ghi đều chịu được 2 lỗi. Giao nhau
  nhỏ nhất 1 nút. Đây là cấu hình an toàn nhất khi tải đọc/ghi tương đương.
- **Cấu hình sai**:
  - `NR + NW = N`: có thể chọn tập đọc và tập ghi rời nhau → đọc không thấy bản ghi mới nhất.
  - `NW <= N/2`: hai lần ghi có thể rời nhau → hai nhánh ghi mâu thuẫn, không xác định
    được giá trị đúng.
- Trong thực tế (ví dụ hệ thống Dyna/Dynamo-style), người thiết kế chọn `NR, NW`
  theo tỉ lệ đọc/ghi, mức độ chịu lỗi mong muốn và chi phí độ trễ mạng.

## 5. Mô phỏng hệ thống Key-Value thật (`kv_cluster.py`)
Ngoài việc kiểm tra bất đẳng thức, `kv_cluster.py` mô phỏng cụm `N` replica:
- Mỗi `Replica` có `store` riêng: `key -> (version, value)` và cờ `alive`.
- `put(key, value)`: proxy chọn `NW` replica còn sống (xoay vòng để mỗi lần một tập
  khác nhau), gán `version` tăng dần; thành công khi số ACK `>= NW`.
- `get(key)`: chọn `NR` replica còn sống (xoay vòng), nhận câu trả lời từ các nút
  sống, chọn bản ghi có `version` lớn nhất; thành công khi số câu trả lời `>= NR`.
- Nút chết không nhận ghi, không trả lời đọc.

### 5.1 Kịch bản read-heavy / write-heavy / balanced
- **Read-heavy** (`N=5, NR=2, NW=4`), **write-heavy** (`N=5, NR=4, NW=3`),
  **balanced** (`N=5, NR=3, NW=3`): mỗi vòng `put` rồi `get` từ tập nút khác nhau
  (xoay vòng). Script `assert` mọi lần đọc trả đúng giá trị vừa ghi và tập đọc /
  tập ghi luôn có nút chung.

### 5.2 Sự cố node thật
Với `f = 0..N`: tạo cụm mới, `kill` `f` nút đầu, rồi **thực sự gọi** `put` và `get`:
- `put` thành công khi `ACK >= NW` ⇔ còn `>= NW` nút sống.
- `get` thành công khi có `>= NR` nút sống trả lời.
- Mọi lần `get` thành công đều trả đúng giá trị mới nhất (không bao giờ stale).
Bảng trong log ghi rõ số ACK/NW, số phản hồi/NR và giá trị đọc được.

### 5.3 Vi phạm của cấu hình sai
- `NR + NW = N` (`N=5, NR=2, NW=3`): ghi `OLD` vào `{3,4,5}`, ghi `NEW` (version
  mới hơn) vào `{1,2,3}`; đọc từ `{4,5}` (rời tập ghi mới) → nhận `OLD` → **stale read**.
- `NW <= N/2` (`N=5, NR=3, NW=2`): hai writer ghi `A` vào `{1,2}` và `B` vào `{4,5}`
  cùng version → đọc `{1,2,3}` ra `A`, đọc `{3,4,5}` ra `B` → **hai nhánh ghi mâu thuẫn**.

Các kịch bản trên nằm ở Phần 5–7 của `run_demo.py` và đều có `assert`.

## 6. Minh chứng
- Mã nguồn: `quorum_validator.py`, `kv_cluster.py`, `run_demo.py`.
- Kết quả console: `trace_output.log`.
- Chạy lại: `python run_demo.py`.
