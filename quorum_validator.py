"""quorum_validator.py - Kiểm chứng Quorum Gifford cho hệ thống khóa-giá trị.

Hai bất đẳng thức của Gifford (N replica, NW nút cho mỗi lần ghi, NR nút cho mỗi lần đọc):

    (1) NR + NW > N        -> mọi tập đọc và mọi tập ghi luôn giao nhau
    (2) NW > N / 2         -> NW là đa số, mọi cặp tập ghi luôn giao nhau

Dùng số nguyên (2 * NW > N) để tránh sai số dấu phẩy động.
Chỉ dùng thư viện chuẩn của Python.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Dict, List, Set, Tuple


@dataclass(frozen=True)
class QuorumConfig:
    name: str
    N: int
    NR: int
    NW: int
    expected_valid: bool
    note: str = ""


# Các cấu hình kiểm thử: cân bằng, đọc nhiều, ghi nhiều và các cấu hình sai cố ý.
CONFIGS: List[QuorumConfig] = [
    QuorumConfig("Cân bằng (đa số)", N=5, NR=3, NW=3, expected_valid=True,
                 note="Đọc và ghi đều chịu được 2 lỗi"),
    QuorumConfig("Đọc nhiều (NR nhỏ, NW lớn)", N=5, NR=2, NW=4, expected_valid=True,
                 note="Đọc chịu 3 lỗi, ghi chỉ chịu 1 lỗi"),
    QuorumConfig("Đọc rất nhiều (NR = 1)", N=5, NR=1, NW=5, expected_valid=True,
                 note="Đọc chịu 4 lỗi, ghi không chịu được lỗi nào"),
    QuorumConfig("Ghi nhiều (NW nhỏ nhất, NR lớn)", N=5, NR=4, NW=3, expected_valid=True,
                 note="Ghi chịu 2 lỗi, đọc chỉ chịu 1 lỗi"),
    QuorumConfig("Cụm nhỏ N = 3", N=3, NR=2, NW=2, expected_valid=True,
                 note="NR = NW = 2: chịu được 1 lỗi"),
    QuorumConfig("SAI: NR + NW = N", N=5, NR=2, NW=3, expected_valid=False,
                 note="Tập đọc và tập ghi có thể rời nhau"),
    QuorumConfig("SAI: NW = N/2", N=5, NR=4, NW=2, expected_valid=False,
                 note="NW không phải đa số, hai tập ghi có thể rời nhau"),
    QuorumConfig("SAI: N = 4, NR + NW = N", N=4, NR=1, NW=3, expected_valid=False,
                 note="1 + 3 = 4 không lớn hơn 4"),
]


def validate_basic(N: int, NR: int, NW: int) -> Dict[str, object]:
    """Kiểm tra hai bất đẳng thức Gifford và trả về kết quả chi tiết."""
    if not (1 <= NR <= N and 1 <= NW <= N):
        raise ValueError(f"NR={NR}, NW={NW} phải nằm trong [1, N={N}]")
    if N < 1:
        raise ValueError("N phải >= 1")

    rw_intersect = (NR + NW) > N          # (1) NR + NW > N
    write_majority = (2 * NW) > N         # (2) NW > N/2
    return {
        "rw_intersect": rw_intersect,
        "write_majority": write_majority,
        "valid": rw_intersect and write_majority,
        # Kích thước giao nhỏ nhất giữa một tập đọc (NR nút) và một tập ghi (NW nút).
        "min_rw_intersection": max(0, NR + NW - N),
        # Số lỗi tối đa mà đọc / ghi chịu được (vẫn còn đủ N - f nút sống).
        "max_read_failures": N - NR,
        "max_write_failures": N - NW,
    }


def all_quorum_sets(N: int, size: int) -> List[frozenset]:
    """Sinh mọi tập con kích thước `size` của N nút (đánh số 1..N)."""
    return [frozenset(c) for c in combinations(range(1, N + 1), size)]


def verify_by_enumeration(N: int, NR: int, NW: int) -> Dict[str, object]:
    """Kiểm chứng giao nhau bằng cách liệt kê toàn bộ tập đọc và tập ghi.

    Chỉ dùng cho N nhỏ (bài lab N <= 7) để đối chiếu với công thức.
    """
    reads = all_quorum_sets(N, NR)
    writes = all_quorum_sets(N, NW)

    ww_pairs = ww_ok = 0
    for a in writes:
        for b in writes:
            ww_pairs += 1
            if a & b:
                ww_ok += 1

    rw_pairs = rw_ok = 0
    for r in reads:
        for w in writes:
            rw_pairs += 1
            if r & w:
                rw_ok += 1

    return {
        "num_read_sets": len(reads),
        "num_write_sets": len(writes),
        "write_write_pairs": ww_pairs,
        "write_write_intersect": ww_ok == ww_pairs,
        "read_write_pairs": rw_pairs,
        "read_write_intersect": rw_ok == rw_pairs,
    }


def failure_tolerance(N: int, NR: int, NW: int) -> Dict[str, int]:
    """Số lỗi tối đa mà đọc và ghi chịu được."""
    return {"read": N - NR, "write": N - NW}


def simulate_failures(N: int, NR: int, NW: int) -> List[Dict[str, object]]:
    """Mô phỏng f nút chết (f = 0..N), xem đọc/ghi còn thực hiện được không.

    Đọc cần ít nhất NR nút sống, ghi cần ít nhất NW nút sống.
    """
    rows: List[Dict[str, object]] = []
    for failed in range(N + 1):
        alive = N - failed
        rows.append({
            "failed": failed,
            "alive": alive,
            "read_ok": alive >= NR,
            "write_ok": alive >= NW,
        })
    return rows


def format_sets(N: int, size: int) -> str:
    """In danh sách tập quorum dạng {1,2} {1,3} ... (tối đa vài tập đầu)."""
    sets = all_quorum_sets(N, size)
    shown = ", ".join("{" + ",".join(str(x) for x in sorted(s)) + "}" for s in sets[:6])
    if len(sets) > 6:
        shown += f", ... ({len(sets)} tập)"
    return shown
