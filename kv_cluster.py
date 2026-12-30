"""kv_cluster.py - Mô phỏng hệ thống Key-Value có quorum (Gifford) để kiểm chứng.

Không chỉ kiểm tra bất đẳng thức: module này mô phỏng N replica thật trong bộ nhớ.
Mỗi replica giữ store riêng: key -> (version, value). Client ghi vào NW replica
(put) và đọc từ NR replica (get), mỗi lần chọn tập nút khác nhau (xoay vòng).

Quy tắc:
  - put(key, value): chọn NW replica còn sống, mỗi replica nhận bản ghi có version
    tăng dần. Thành công khi số ACK >= NW.
  - get(key): chọn NR replica còn sống, trả về giá trị có version lớn nhất trong
    số NR câu trả lời. Thành công khi số câu trả lời >= NR.
  - Nút chết không nhận ghi, không trả lời đọc.

Dùng số nguyên, chỉ thư viện chuẩn Python.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Entry:
    version: int
    value: str
    writer: str = ""


@dataclass
class OpResult:
    ok: bool
    acks: int
    required: int
    nodes: List[int]
    value: Optional[str] = None
    version: Optional[int] = None
    reason: str = ""
    conflict: bool = False


class Replica:
    def __init__(self, node_id: int) -> None:
        self.node_id = node_id
        self.alive = True
        self.store: Dict[str, Entry] = {}

    def apply(self, key: str, entry: Entry) -> bool:
        """Nhận bản ghi nếu nút còn sống và version không cũ hơn bản đang giữ."""
        if not self.alive:
            return False
        cur = self.store.get(key)
        if cur is None or entry.version >= cur.version:
            self.store[key] = Entry(entry.version, entry.value, entry.writer)
        return True


class KVCluster:
    """Cụm N replica với tham số quorum NR (đọc) và NW (ghi)."""

    def __init__(self, N: int, NR: int, NW: int) -> None:
        self.N = N
        self.NR = NR
        self.NW = NW
        self.replicas = {i: Replica(i) for i in range(1, N + 1)}
        self._version = 0
        self._cursor_w = 0
        self._cursor_r = 0

    # -- trạng thái nút ------------------------------------------------- #
    def alive_ids(self) -> List[int]:
        return [i for i in sorted(self.replicas) if self.replicas[i].alive]

    def kill(self, node_id: int) -> None:
        self.replicas[node_id].alive = False

    def _pick(self, count: int, cursor_attr: str) -> List[int]:
        """Chọn `count` nút còn sống, xoay vòng để mỗi lần một tập khác nhau."""
        alive = self.alive_ids()
        if len(alive) < count:
            return alive
        start = getattr(self, cursor_attr) % len(alive)
        chosen = [alive[(start + j) % len(alive)] for j in range(count)]
        setattr(self, cursor_attr, start + count)
        return chosen

    # -- thao tác client ------------------------------------------------ #
    def put(self, key: str, value: str, version: Optional[int] = None,
            nodes: Optional[List[int]] = None, writer: str = "client") -> OpResult:
        """Ghi key=value vào tập ghi (mặc định NW nút sống, xoay vòng)."""
        targets = list(nodes) if nodes is not None else self._pick(self.NW, "_cursor_w")
        if version is None:
            self._version += 1
            version = self._version
        entry = Entry(version=version, value=value, writer=writer)
        acks = sum(1 for nid in targets if self.replicas[nid].apply(key, entry))
        ok = acks >= self.NW and len(targets) >= self.NW
        reason = "" if ok else f"chỉ {acks}/{self.NW} ACK"
        return OpResult(ok=ok, acks=acks, required=self.NW, nodes=targets,
                        version=version, reason=reason)

    def get(self, key: str, nodes: Optional[List[int]] = None) -> OpResult:
        """Đọc key từ tập đọc (mặc định NR nút sống, xoay vòng); trả bản mới nhất."""
        targets = list(nodes) if nodes is not None else self._pick(self.NR, "_cursor_r")
        replies = []
        for nid in targets:
            rep = self.replicas[nid]
            if rep.alive:
                replies.append((nid, rep.store.get(key)))
        if len(replies) < self.NR:
            return OpResult(ok=False, acks=len(replies), required=self.NR, nodes=targets,
                            reason=f"chỉ {len(replies)}/{self.NR} phản hồi")
        entries = [(nid, e) for nid, e in replies if e is not None]
        if not entries:
            return OpResult(ok=True, acks=len(replies), required=self.NR, nodes=targets,
                            value=None, version=None, reason="chưa có bản ghi")
        best_version = max(e.version for _, e in entries)
        best_entries = [(nid, e) for nid, e in entries if e.version == best_version]
        values = {e.value for _, e in best_entries}
        conflict = len(values) > 1
        best_nid, best = best_entries[0]
        return OpResult(ok=True, acks=len(replies), required=self.NR, nodes=targets,
                        value=best.value, version=best.version, conflict=conflict)


def read_heavy_scenario(N: int = 5, NR: int = 2, NW: int = 4, rounds: int = 4) -> List[dict]:
    """Kịch bản đọc nhiều: mỗi vòng put rồi get từ tập nút khác nhau."""
    cluster = KVCluster(N=N, NR=NR, NW=NW)
    rows: List[dict] = []
    for i in range(1, rounds + 1):
        key = f"k{i}"
        value = f"v{i}"
        w = cluster.put(key, value)
        r = cluster.get(key)
        rows.append({
            "round": i, "key": key, "written": value, "expected": value,
            "write_ok": w.ok, "write_nodes": w.nodes, "write_acks": w.acks,
            "read_ok": r.ok, "read_nodes": r.nodes, "read_acks": r.acks,
            "read_value": r.value, "version": r.version,
            "intersection": sorted(set(w.nodes) & set(r.nodes)) if w.ok and r.ok else [],
        })
    return rows


def write_heavy_scenario(N: int = 5, NR: int = 4, NW: int = 3, rounds: int = 4) -> List[dict]:
    """Kịch bản ghi nhiều: ghi nhiều lần liên tiếp rồi đọc bản mới nhất."""
    cluster = KVCluster(N=N, NR=NR, NW=NW)
    rows: List[dict] = []
    for i in range(1, rounds + 1):
        key = "counter"
        value = str(i * 10)
        w = cluster.put(key, value)
        if i % 2 == 0 or i == rounds:
            r = cluster.get(key)
            rows.append({
                "round": i, "key": key, "written": value, "expected": value,
                "write_ok": w.ok, "write_nodes": w.nodes, "write_acks": w.acks,
                "read_ok": r.ok, "read_nodes": r.nodes, "read_acks": r.acks,
                "read_value": r.value, "version": r.version,
                "intersection": sorted(set(w.nodes) & set(r.nodes)) if w.ok and r.ok else [],
            })
    return rows


def failure_scenario(N: int, NR: int, NW: int) -> List[dict]:
    """Với f = 0..N nút chết: thực sự thử put + get trên cụm mới."""
    rows: List[dict] = []
    for failed in range(N + 1):
        cluster = KVCluster(N=N, NR=NR, NW=NW)
        dead = list(range(1, failed + 1))
        for nid in dead:
            cluster.kill(nid)
        w = cluster.put("k", "v")
        r = cluster.get("k") if w.ok else None
        rows.append({
            "failed": failed,
            "dead": dead,
            "alive": cluster.alive_ids(),
            "write_ok": w.ok,
            "write_acks": w.acks,
            "read_ok": bool(r and r.ok),
            "read_acks": r.acks if r else 0,
            "read_value": r.value if r else None,
            "read_matches": bool(r and r.ok and r.value == "v"),
        })
    return rows
