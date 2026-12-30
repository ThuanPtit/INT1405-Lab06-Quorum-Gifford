"""run_demo.py - Lab 06: kiểm chứng Quorum Gifford (NR + NW > N, NW > N/2).

Chạy: python run_demo.py
Kết quả được in ra console và lưu vào trace_output.log (UTF-8).
"""

from __future__ import annotations

import sys
from typing import TextIO

from quorum_validator import (
    CONFIGS,
    QuorumConfig,
    failure_tolerance,
    format_sets,
    simulate_failures,
    validate_basic,
    verify_by_enumeration,
)
from kv_cluster import (
    KVCluster,
    failure_scenario,
    read_heavy_scenario,
    write_heavy_scenario,
)


class Tee:
    """Ghi đồng thời ra console và file log."""

    def __init__(self, *streams: TextIO) -> None:
        self.streams = streams

    def write(self, data: str) -> int:
        for stream in self.streams:
            stream.write(data)
        return len(data)

    def flush(self) -> None:
        for stream in self.streams:
            stream.flush()


def banner(text: str) -> None:
    print("\n" + "=" * 84)
    print("  " + text)
    print("=" * 84)


def print_config_check(cfg: QuorumConfig) -> None:
    basic = validate_basic(cfg.N, cfg.NR, cfg.NW)
    enum = verify_by_enumeration(cfg.N, cfg.NR, cfg.NW)
    valid = bool(basic["valid"])

    print(f"\nCấu hình: {cfg.name}  [N={cfg.N}, NR={cfg.NR}, NW={cfg.NW}]")
    if cfg.note:
        print(f"  Ghi chú: {cfg.note}")
    print(f"  (1) NR + NW > N      : {cfg.NR} + {cfg.NW} = {cfg.NR + cfg.NW} "
          f"{'>' if basic['rw_intersect'] else '<='} {cfg.N}  -> "
          f"{'ĐÚNG' if basic['rw_intersect'] else 'SAI'}")
    print(f"  (2) NW > N/2         : 2*{cfg.NW} = {2 * cfg.NW} "
          f"{'>' if basic['write_majority'] else '<='} {cfg.N}  -> "
          f"{'ĐÚNG' if basic['write_majority'] else 'SAI'}")
    print(f"  Kết luận             : {'HỢP LỆ' if valid else 'KHÔNG HỢP LỆ'}"
          f"  (mong đợi: {'HỢP LỆ' if cfg.expected_valid else 'KHÔNG HỢP LỆ'})")

    if valid:
        print(f"  Giao nhỏ nhất giữa 1 tập đọc và 1 tập ghi: {basic['min_rw_intersection']} nút")
        print(f"  Chịu lỗi tối đa      : đọc {basic['max_read_failures']} nút, "
              f"ghi {basic['max_write_failures']} nút")

    print(f"  Liệt kê tập ghi (NW={cfg.NW}): {format_sets(cfg.N, cfg.NW)}")
    print(f"  Liệt kê tập đọc (NR={cfg.NR}): {format_sets(cfg.N, cfg.NR)}")
    print(f"  Kiểm chứng liệt kê   : {enum['num_read_sets']} tập đọc, "
          f"{enum['num_write_sets']} tập ghi")
    print(f"    - Mọi cặp ghi-ghi giao nhau ({enum['write_write_pairs']} cặp): "
          f"{'CÓ' if enum['write_write_intersect'] else 'KHÔNG'}")
    print(f"    - Mọi cặp đọc-ghi giao nhau ({enum['read_write_pairs']} cặp): "
          f"{'CÓ' if enum['read_write_intersect'] else 'KHÔNG'}")

    # Đối chiếu công thức với liệt kê: hai cách phải cho cùng kết quả.
    assert enum["write_write_intersect"] == bool(basic["write_majority"]), cfg.name
    assert enum["read_write_intersect"] == bool(basic["rw_intersect"]), cfg.name
    assert valid == cfg.expected_valid, cfg.name


def print_failure_table(cfg: QuorumConfig) -> None:
    print(f"\nMô phỏng lỗi cho cấu hình [{cfg.name}] N={cfg.N}, NR={cfg.NR}, NW={cfg.NW}:")
    print("  +--------+---------+----------------+-----------------+")
    print("  | Số lỗi | Còn lại | Đọc khả dụng?  | Ghi khả dụng?   |")
    print("  +--------+---------+----------------+-----------------+")
    for row in simulate_failures(cfg.N, cfg.NR, cfg.NW):
        read_text = "CÓ" if row["read_ok"] else "KHÔNG"
        write_text = "CÓ" if row["write_ok"] else "KHÔNG"
        print(f"  | {row['failed']:^6} | {row['alive']:^7} | {read_text:<14} | {write_text:<15} |")
    print("  +--------+---------+----------------+-----------------+")
    tol = failure_tolerance(cfg.N, cfg.NR, cfg.NW)
    print(f"  => Đọc chịu tối đa {tol['read']} lỗi, ghi chịu tối đa {tol['write']} lỗi.")


def print_kv_rows(title: str, rows: list, config_text: str) -> None:
    print(f"\nKịch bản Key-Value thật - {title} ({config_text}):")
    print("  +-------+---------+---------+------------------+-----------------+------------------+------------+")
    print("  | Vòng  | Key     | Ghi OK? | Tập ghi (ACK)    | Tập đọc (ACK)   | Giá trị đọc      | Giao nhau  |")
    print("  +-------+---------+---------+------------------+-----------------+------------------+------------+")
    for row in rows:
        w_nodes = "{" + ",".join(map(str, row["write_nodes"])) + "}"
        r_nodes = "{" + ",".join(map(str, row["read_nodes"])) + "}"
        inter = "{" + ",".join(map(str, row["intersection"])) + "}"
        print(f"  | {row['round']:^5} | {row['key']:<7} | "
              f"{'CÓ' if row['write_ok'] else 'KHÔNG':<7} | "
              f"{w_nodes + '(' + str(row['write_acks']) + ')':<16} | "
              f"{r_nodes + '(' + str(row['read_acks']) + ')':<15} | "
              f"{str(row['read_value']):<16} | {inter:<10} |")
        assert row["write_ok"] and row["read_ok"], row
        assert row["read_value"] == row["expected"], row
        assert row["intersection"], row  # NR + NW > N -> luôn có nút chung
    print("  +-------+---------+---------+------------------+-----------------+------------------+------------+")
    print("  => Mọi lần đọc đều trả đúng giá trị vừa ghi; tập đọc và tập ghi luôn giao nhau.")


def print_kv_failures(cfg: QuorumConfig) -> None:
    rows = failure_scenario(cfg.N, cfg.NR, cfg.NW)
    print(f"\nMô phỏng lỗi THẬT trên cụm Key-Value [{cfg.name}] N={cfg.N}, NR={cfg.NR}, NW={cfg.NW}:")
    print("  +--------+---------+------------------+------------------+------------------+--------------+")
    print("  | Số lỗi | Còn lại | Ghi (ACK/NW)     | Đọc (trả lời/NR) | Giá trị đọc      | Đọc đúng?    |")
    print("  +--------+---------+------------------+------------------+------------------+--------------+")
    for row in rows:
        w_txt = f"{'CÓ' if row['write_ok'] else 'KHÔNG'} ({row['write_acks']}/{cfg.NW})"
        r_txt = f"{'CÓ' if row['read_ok'] else 'KHÔNG'} ({row['read_acks']}/{cfg.NR})"
        val = row["read_value"] if row["read_ok"] else "-"
        ok = "CÓ" if row["read_matches"] else ("-" if not row["read_ok"] else "KHÔNG")
        print(f"  | {row['failed']:^6} | {len(row['alive']):^7} | {w_txt:<16} | {r_txt:<16} | {str(val):<16} | {ok:<12} |")
        # Đọc chỉ thành công khi còn >= NR nút sống; ghi khi còn >= NW nút sống.
        assert row["write_ok"] == (len(row["alive"]) >= cfg.NW), row
        assert row["read_ok"] == (row["write_ok"] and len(row["alive"]) >= cfg.NR), row
        if row["read_ok"]:
            assert row["read_matches"], row  # không bao giờ đọc phải giá trị cũ/sai
    print("  +--------+---------+------------------+------------------+------------------+--------------+")
    tol = failure_tolerance(cfg.N, cfg.NR, cfg.NW)
    print(f"  => Thực tế: đọc chịu {tol['read']} lỗi, ghi chịu {tol['write']} lỗi; "
          f"mọi lần đọc thành công đều thấy bản ghi mới nhất.")


def print_invalid_violations() -> None:
    print("\nVi phạm cụ thể của cấu hình SAI (mô phỏng trên cụm Key-Value thật):")

    # (a) NR + NW = N: tập đọc và tập ghi có thể rời nhau -> đọc trúng bản cũ.
    cluster = KVCluster(N=5, NR=2, NW=3)
    w1 = cluster.put("k", "OLD", nodes=[3, 4, 5])
    w2 = cluster.put("k", "NEW", nodes=[1, 2, 3])
    r = cluster.get("k", nodes=[4, 5])
    print("  (a) N=5, NR=2, NW=3 (NR + NW = 5 = N):")
    print(f"      Ghi OLD (v{w1.version}) vào {{3,4,5}}; ghi NEW (v{w2.version}) vào {{1,2,3}}.")
    print(f"      Đọc từ {{4,5}} -> nhận '{r.value}' (version {r.version}) "
          f"trong khi bản mới nhất là 'NEW' (version {w2.version}).")
    print("      => ĐỌC TRƯỢT BẢN MỚI (stale read): tập đọc {4,5} rời tập ghi {1,2,3}.")
    assert r.ok and r.value == "OLD" and r.version < w2.version, r

    # (b) NW <= N/2: hai lần ghi có thể rời nhau -> hai nhánh mâu thuẫn.
    cluster2 = KVCluster(N=5, NR=3, NW=2)
    a = cluster2.put("k", "A", version=1, nodes=[1, 2], writer="W_A")
    b = cluster2.put("k", "B", version=1, nodes=[4, 5], writer="W_B")
    ra = cluster2.get("k", nodes=[1, 2, 3])
    rb = cluster2.get("k", nodes=[3, 4, 5])
    print("  (b) N=5, NR=3, NW=2 (NW = N/2, không phải đa số):")
    print(f"      Writer A ghi 'A' vào {{1,2}}; Writer B ghi 'B' vào {{4,5}} (cùng version 1).")
    print(f"      Đọc từ {{1,2,3}} -> '{ra.value}'; đọc từ {{3,4,5}} -> '{rb.value}'.")
    print("      => HAI NHÁNH GHI MÂU THUẪN: không có giá trị đúng duy nhất.")
    assert a.ok and b.ok and ra.ok and rb.ok and ra.value == "A" and rb.value == "B"


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    log_file = open("trace_output.log", "w", encoding="utf-8")
    original = sys.stdout
    sys.stdout = Tee(original, log_file)
    try:
        print("=" * 84)
        print("  LAB 06 - KIỂM CHỨNG QUORUM GIFFORD (HỆ THỐNG KHÓA - GIÁ TRỊ)")
        print("=" * 84)
        print("Bất đẳng thức Gifford:")
        print("  (1) NR + NW > N     : tập đọc và tập ghi luôn giao nhau -> đọc thấy bản ghi mới nhất")
        print("  (2) NW > N / 2      : NW là đa số -> hai lần ghi luôn giao nhau, không mất dữ liệu")
        print("N = tổng số replica, NW = số replica ghi thành công, NR = số replica đọc.")

        banner("PHẦN 1: KIỂM TRA BẤT ĐẲNG THỨC CHO TỪNG CẤU HÌNH")
        for cfg in CONFIGS:
            print_config_check(cfg)
        print("\n[Tất cả kiểm tra công thức, liệt kê và mong đợi đều khớp.]")

        banner("PHẦN 2: MÔ PHỎNG LỖI (ĐỌC NHIỀU / GHI NHIỀU / CHỊU LỖI)")
        valid_configs = [cfg for cfg in CONFIGS if validate_basic(cfg.N, cfg.NR, cfg.NW)["valid"]]
        for cfg in valid_configs:
            print_failure_table(cfg)

        banner("PHẦN 3: CÁC TÌNH HUỐNG LỖI CỤ THỂ")
        # Kịch bản 1: cấu hình đọc nhiều, 1 nút chết -> ghi không thể đủ NW = 5.
        print("\nKịch bản A - Đọc nhiều (N=5, NR=1, NW=5):")
        print("  S1 chết -> còn 4 nút sống.")
        print("  Đọc: cần 1 nút -> CÓ (đọc nhanh, chịu 4 lỗi).")
        print("  Ghi: cần 5 nút -> KHÔNG (mọi lần ghi bị chặn khi có dù chỉ 1 lỗi).")
        # Kịch bản 2: cấu hình ghi nhiều, 2 nút chết -> đọc không đủ NR = 4.
        print("\nKịch bản B - Ghi nhiều (N=5, NR=4, NW=3):")
        print("  S1, S2 chết -> còn 3 nút sống.")
        print("  Ghi: cần 3 nút -> CÓ (ghi chịu 2 lỗi).")
        print("  Đọc: cần 4 nút -> KHÔNG (đọc chỉ chịu 1 lỗi).")
        print("\nKịch bản C - Cân bằng (N=5, NR=3, NW=3):")
        print("  S1, S2 chết -> còn 3 nút sống -> CẢ ĐỌC VÀ GHI ĐỀU CÓ.")
        print("  Mọi cặp đọc-ghi giao nhau ít nhất 1 nút; mọi cặp ghi-ghi giao nhau ít nhất 1 nút.")

        banner("PHẦN 4: KẾT LUẬN VỀ SỰ ĐÁNH ĐỔI")
        print("1. NR càng nhỏ (đọc nhiều) -> đọc càng nhanh, chịu nhiều lỗi đọc hơn,")
        print("   nhưng NW bị đẩy lên gần N -> ghi đắt và dễ bị chặn khi có lỗi.")
        print("2. NW nhỏ nhất là đa số (> N/2) -> ghi nhiều được lợi về độ trễ ghi,")
        print("   đổi lại NR phải lớn để bảo đảm NR + NW > N -> đọc đắt hơn.")
        print("3. Cân bằng NR = NW = đa số cho độ chịu lỗi tốt nhất cho cả hai phía")
        print("   (N=5: chịu 2 lỗi; N=3: chịu 1 lỗi).")
        print("4. Cấu hình sai (NR+NW = N hoặc NW <= N/2) có thể khiến đọc không thấy")
        print("   bản ghi mới nhất hoặc hai lần ghi ghi đè mâu thuẫn nhau.")

        # =====================================================================
        # PHẦN 5: MÔ PHỎNG HỆ THỐNG KEY-VALUE THẬT (REPLICA / PUT / GET / VERSION)
        # =====================================================================
        banner("PHẦN 5: MÔ PHỎNG HỆ THỐNG KEY-VALUE (PUT/GET/VERSION TRÊN N REPLICA)")
        print("Mỗi replica giữ store riêng: key -> (version, value).")
        print("put ghi vào NW nút còn sống; get đọc từ NR nút còn sống và chọn version lớn nhất.")
        print("Mỗi lần chọn tập nút khác nhau (xoay vòng) để kiểm chứng giao nhau.")

        print_kv_rows("Đọc nhiều (read-heavy)",
                      read_heavy_scenario(N=5, NR=2, NW=4, rounds=4),
                      "N=5, NR=2, NW=4")
        print_kv_rows("Ghi nhiều (write-heavy)",
                      write_heavy_scenario(N=5, NR=4, NW=3, rounds=4),
                      "N=5, NR=4, NW=3")
        print_kv_rows("Cân bằng (balanced)",
                      read_heavy_scenario(N=5, NR=3, NW=3, rounds=4),
                      "N=5, NR=3, NW=3")

        banner("PHẦN 6: MÔ PHỎNG SỰ CỐ NODE THẬT TRÊN CỤM KEY-VALUE")
        for cfg in valid_configs[:4]:
            print_kv_failures(cfg)

        banner("PHẦN 7: VI PHẠM CỤ THỂ KHI CẤU HÌNH SAI")
        print_invalid_violations()
        print("\n[HOÀN TẤT] Đã lưu log vào trace_output.log")
        return 0
    finally:
        sys.stdout.flush()
        sys.stdout = original
        log_file.close()


if __name__ == "__main__":
    sys.exit(main())
