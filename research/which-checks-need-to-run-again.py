"""Tantu Research | Which checks need to run again? | companion 2.0
Python 3.10+, SQLite. Offline. Aggregate checks, graph enumeration and
a fresh local SQL benchmark. No model inference or historical timing replay.
"""
from itertools import combinations
from statistics import median
import platform
import random
import sqlite3
import time

# Historical marginal counts only. Each model had 9 opportunities per arm.
# Format: Llama passes, Qwen passes, total input, total output.
MARGINS = {
    "A": (4, 7, 65340, 312),
    "B": (1, 3, 5046, 293),
    "C": (2, 6, 67689, 1910),
    "D": (3, 7, 5013, 310),
    "E": (4, 9, 7938, 291),
    "F": (4, 8, 5232, 306),
    "G": (1, 8, 5292, 297),
    "H": (0, 3, 3981, 306),
    "J": (5, 9, 4809, 313),
    "K": (5, 9, 4563, 302),
    "N": (0, 3, 3528, 306),
    "U": (4, 8, 11166, 295),
}
# Balanced passes, three tasks x eight rotations/order pairs, Llama then Qwen.
BALANCED = {
    "F": [[6,5,0],[8,8,8]],
    "J": [[7,4,0],[8,6,7]],
    "K": [[7,4,0],[8,6,8]],
}
# Two central order statistics of eight paired SQL / incremental ratios.
CENTERS = {
    "three": (24.0154343, 24.7130591),
    "decision": (27.5060899, 29.3450236),
    "missing": (25.8948218, 26.1428088),
    "shared": (0.7062493, 0.7125602),
}


def check(condition, detail):
    if not condition:
        raise AssertionError(detail)


def aggregate():
    print("Historical arithmetic only. Inputs are published aggregates.")
    tokens = {}
    for arm, (llama, qwen, inp, out) in MARGINS.items():
        tokens[arm] = inp + out
        print(arm, llama + qwen, "/ 18, total tokens", tokens[arm])
    print("Balanced:", {k: sum(map(sum, v)) for k, v in BALANCED.items()})
    reduction = 100 * (1 - tokens["J"] / tokens["A"])
    print("J vs A: %.1f%% fewer tokens" % reduction)
    check(round(reduction, 1) == 92.2, reduction)
    targets = {"three": 24.36, "decision": 28.43, "missing": 26.02, "shared": 0.71}
    for case, center in CENTERS.items():
        result = round(median(center), 2)
        print("Historical center pair", case, result)
        check(result == targets[case], "inconsistent with printed table")
    # Enumerate possible within-model overlaps given only published margins.
    paired = {(0, 0)}
    for j, a in zip(MARGINS["J"][:2], MARGINS["A"][:2]):
        paired = {(wins + j - both, losses + a - both)
                  for wins, losses in paired
                  for both in range(max(0, j + a - 9), min(j, a) + 1)}
    print("Compatible J-only and A-only counts:", sorted(paired))
    check(paired == {(x + 3, x) for x in range(5)}, paired)
    print("This arithmetic cannot verify the underlying observations.")


def forward(edges, changed):
    # Node numbers are in topological order. A failed input blocks descendants.
    blocked = {changed}
    for node in range(5):
        if any(parent in blocked and child == node for parent, child in edges):
            blocked.add(node)
    return blocked


def selective(index, changed):
    affected = set()
    pending = [changed]
    while pending:
        item = pending.pop()
        if item not in affected:
            affected.add(item)
            pending.extend(index[item])
    return affected


def graphs():
    candidates = list(combinations(range(5), 2))
    intact = perturbed = unsafe = missed = 0
    histogram = [0] * 5
    for mask in range(1 << len(candidates)):
        edges = [e for i, e in enumerate(candidates) if (mask >> i) & 1]
        index = [set() for _ in range(5)]
        for a, b in edges:
            index[a].add(b)
        for changed in range(5):
            reference = forward(edges, changed)
            check(selective(index, changed) == reference, (mask, changed))
            intact += 1
            for a, b in edges:
                index[a].remove(b)
                reached = selective(index, changed)
                index[a].add(b)
                check(reached <= reference, "unexpected extra block")
                difference = len(reference - reached)
                perturbed += 1
                unsafe += int(difference > 0)
                missed += difference
                histogram[difference] += 1
    print("Intact matches:", intact, "damaged trials:", perturbed)
    print("Unsafe trials:", unsafe, "missed statuses:", missed, "histogram 0..4:", histogram)
    check(intact == 5120 and perturbed == 25600, "design")
    check((unsafe, missed) == (4898, 5930), "miss count")
    check(histogram == [20702, 4049, 687, 141, 21], "miss distribution")


def measure(scattered):
    # A materialized mapping, not recursive graph traversal. Each group has a
    # decision (slot 0), six dependents and three unrelated records.
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("CREATE TABLE records(id INTEGER PRIMARY KEY, g INTEGER, slot INTEGER, label INTEGER)")
    db.execute("BEGIN")
    ordering = list(range(100000))
    if scattered:
        random.Random(101).shuffle(ordering)
    db.executemany("INSERT INTO records VALUES (?,?,?,0)",
                   ((ordering[i], i // 10, i % 10) for i in range(100000)))
    db.commit()
    start = time.perf_counter_ns()
    db.execute("CREATE INDEX by_group ON records(g,slot)")
    print("SQLite", sqlite3.sqlite_version, "Python", platform.python_version(),
          "index build ms", round((time.perf_counter_ns() - start) / 1e6, 3))
    plans = {"scan": "NOT INDEXED", "index": "INDEXED BY by_group"}
    # Same expression, same table and indexes. Only the query plan changes.
    queries = {name: "UPDATE records " + plan +
               " SET label=1 WHERE g < ? AND slot BETWEEN ? AND 6"
               for name, plan in plans.items()}
    for name, statement in queries.items():
        explanation = str(list(db.execute("EXPLAIN QUERY PLAN " + statement, (1, 1))))
        print(name, explanation)
        check(("SCAN" if name == "scan" else "SEARCH") in explanation, "plan changed")
    rng = random.Random(1729)
    for size in (1, 100, 1000, 5000, 10000):
        lower = 1 if size == 1 else 0
        # Independent expected positions from group layout, also count extras.
        expected = [0] * 100000
        for start in range(0, 10 * size, 10):
            for offset in range(lower, 7):
                expected[ordering[start + offset]] = 1
        orders = [("scan", "index"), ("index", "scan")] * 4
        rng.shuffle(orders)
        ratios = []
        for trial, order in enumerate([("scan", "index")] + orders):
            wall = {}
            for method in order:
                db.execute("BEGIN")
                t0 = time.perf_counter_ns()
                db.execute(queries[method], (size, lower))
                wall[method] = time.perf_counter_ns() - t0
                labels = [r[0] for r in db.execute("SELECT label FROM records ORDER BY id")]
                check(labels == expected, (method, size))
                db.rollback()
            if trial:
                ratios.append(wall["scan"] / wall["index"])
                print("pair", size, trial, order[0], wall["scan"], wall["index"])
        print("RESULT", "shuffled" if scattered else "grouped", size, "labels", sum(expected), "median scan/index", round(median(ratios), 3),
              "index wins", sum(v > 1 for v in ratios), "of", len(ratios))
    db.close()


if __name__ == "__main__":
    aggregate()
    graphs()
    measure(False)
    measure(True)
