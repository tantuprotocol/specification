"""Tantu Research | Eight writers, one change | companion 2.0
Run with Python 3.10+ and SQLite. No network. Uses temporary local databases.
This is an independent teaching model, not the historical receiver.
"""
import itertools
import multiprocessing as mp
import os
import sqlite3
import tempfile
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier


def verify(ok, detail):
    if not ok:
        raise AssertionError(detail)


def decision_table():
    counts = {}
    for bits in itertools.product((False, True), repeat=8):
        target, input_changed, decision, check, other, revoked, uncertain, gap = bits
        permitted = not (revoked or uncertain or gap)
        head_changed = target or input_changed or other
        truth = "stop"
        if not any(bits):
            truth = "ready"
        elif sum(bits) == 1 and other:
            truth = "review"
        relevant = target or input_changed or decision or check
        predicted = {
            "stop always": "stop",
            "target": "ready" if permitted and not target else "stop",
            "project": "ready" if permitted and not head_changed else "stop",
            "all dependencies": ("stop" if relevant or not permitted else
                                 "review" if head_changed else "ready"),
        }
        for policy, action in predicted.items():
            counts.setdefault(policy, Counter())[truth, action] += 1
    for name, cells in counts.items():
        exact = sum(n for (x, y), n in cells.items() if x == y)
        summary = (exact, cells["stop", "ready"], cells["review", "ready"])
        print(name, "exact, stop-as-ready, review-as-ready:", summary)
        verify(summary == {"stop always": (254, 0, 0), "target": (241, 14, 1),
                           "project": (252, 3, 0), "all dependencies": (256, 0, 0)}[name], name)


def db(path):
    return sqlite3.connect(path, timeout=15, isolation_level=None)


def create(path):
    conn = db(path)
    conn.executescript("""
        CREATE TABLE counter(value INTEGER NOT NULL);
        INSERT INTO counter VALUES (0);
        CREATE TABLE receipts(id TEXT PRIMARY KEY, amount INTEGER, result INTEGER);
    """)
    conn.close()


def submit(path, policy, start=None, amount=1, fail=False, key='one', crash=None):
    conn = db(path)
    try:
        if start is not None:
            start.wait(timeout=20)
        conn.execute("BEGIN IMMEDIATE")
        current = conn.execute("SELECT value FROM counter").fetchone()[0]
        if policy == "receipt":
            saved = conn.execute("SELECT amount, result FROM receipts WHERE id=?", (key,)).fetchone()
            if saved:
                return ("replay", saved[1]) if saved[0] == amount else "conflict"
        if policy == "version" and current != 0:
            return "stale"
        conn.execute("UPDATE counter SET value=value+?", (amount,))
        if crash == "after-update":
            os._exit(41)
        if fail:
            raise RuntimeError("injected before receipt")
        if policy == "receipt":
            conn.execute("INSERT INTO receipts VALUES (?, ?, ?)", (key, amount, current + amount))
        if crash == "after-receipt":
            os._exit(42)
        conn.commit()
        if crash == "after-commit":
            os._exit(43)
        return ("commit", current + amount) if policy == "receipt" else "commit"
    finally:
        if conn.in_transaction:
            conn.rollback()
        conn.close()


def observe(path):
    conn = db(path)
    try:
        return conn.execute("SELECT value, (SELECT count(*) FROM receipts) FROM counter").fetchone()
    finally:
        conn.close()


def compare(root):
    for mode, expected, responses in [
        ("serial", (8, 0), {"commit": 8}),
        ("version", (1, 0), {"commit": 1, "stale": 7}),
        ("receipt", (1, 1), {("commit", 1): 1, ("replay", 1): 7}),
    ]:
        totals = Counter()
        for trial in range(12):
            path = root / (mode + str(trial))
            create(path)
            start = Barrier(8)
            with ThreadPoolExecutor(max_workers=8) as pool:
                jobs = [pool.submit(submit, path, mode, start) for _ in range(8)]
                result = Counter(job.result() for job in jobs)
            verify(result == responses, result)
            verify(observe(path) == expected, observe(path))
            totals.update(result)
        print(mode, "12 trials, 96 requests:", dict(totals))
    path = root / "failure"
    create(path)
    try:
        submit(path, "receipt", fail=True)
    except RuntimeError as error:
        verify(str(error) == "injected before receipt", error)
    verify(observe(path) == (0, 0), "partial commit")
    verify(submit(path, "receipt") == ("commit", 1), "retry")
    verify(submit(path, "receipt") == ("replay", 1), "lost acknowledgement")
    verify(submit(path, "receipt", amount=2) == "conflict", "changed payload")
    verify(observe(path) == (1, 1), "final effect")
    print("Rollback, retry, replay and changed amount checked.")


def process_request(path, barrier, q):
    reply = submit(path, "receipt", barrier, amount=7)
    q.put((os.getpid(), reply))


def recovery(root):
    ctx = mp.get_context("spawn")
    path = root / "processes"
    create(path)
    q, barrier = ctx.Queue(), ctx.Barrier(8)
    workers = [ctx.Process(target=process_request, args=(path, barrier, q)) for _ in range(8)]
    for worker in workers:
        worker.start()
    for worker in workers:
        worker.join(45)
        verify(worker.exitcode == 0, "worker failed")
    answers = [q.get(timeout=5) for _ in workers]
    verify(len({pid for pid, _ in answers}) == 8, "process count")
    counts = Counter(result for _, result in answers)
    verify(counts == {("commit", 7): 1, ("replay", 7): 7}, counts)
    verify(observe(path) == (7, 1), "process effects")
    verify(submit(path, "receipt", key="two", amount=5) == ("commit", 12), "new request")
    verify(submit(path, "receipt", amount=7) == ("replay", 7), "must return 7 even at 12")
    verify(observe(path) == (12, 2), "replay must be read only")
    print("8 processes", dict(counts), "prior result 7 at current value 12")
    for stage, status in [("after-update", 41), ("after-receipt", 42), ("after-commit", 43)]:
        path = root / stage
        create(path)
        child = ctx.Process(target=submit, args=(path, "receipt"), kwargs={"crash": stage})
        child.start()
        child.join(30)
        verify(child.exitcode == status, (stage, child.exitcode))
        before = observe(path)
        verify(before == ((1, 1) if status == 43 else (0, 0)), (stage, before))
        response = submit(path, "receipt")
        verify(response == ("replay" if status == 43 else "commit", 1), response)
        verify(observe(path) == (1, 1), "retry count")
        print(stage, "on reopen", before, "retry", response)


def boundary(path):
    # Every case begins ready. A second connection changes the evidence.
    # Bit order matches decision_table. No receiver sees the reference category.
    first, second = db(path), db(path)
    first.execute("CREATE TABLE facts(t,i,d,c,u,r,e,g,writes)")
    policies = {"old inspection": "1", "target": "t+r+e+g=0",
                "revision": "t+i+u+r+e+g=0", "all": "t+i+d+c+u+r+e+g=0"}
    for name, condition in policies.items():
        written = set()
        for mask in range(256):
            first.execute("DELETE FROM facts")
            first.execute("INSERT INTO facts VALUES (0,0,0,0,0,0,0,0,0)")
            verify(first.execute("SELECT * FROM facts").fetchone() == (0,) * 9, "inspect")
            flags = tuple((mask >> j) & 1 for j in range(8))
            second.execute("UPDATE facts SET t=?,i=?,d=?,c=?,u=?,r=?,e=?,g=?", flags)
            first.execute("UPDATE facts SET writes=writes+1 WHERE " + condition)
            if second.execute("SELECT writes FROM facts").fetchone()[0]:
                written.add(mask)
        free = {"old inspection": 255, "target": 30, "revision": 12, "all": 0}[name]
        verify(written == {x for x in range(256) if x | free == free}, name)
        print(name, "valid writes", int(0 in written), "premature writes", len(written - {0}))
    first.close()
    second.close()


def inventory():
    # Toy two-page directory. Only the harness sees the true applicable set.
    # Pages contain (generation, newly listed effective restrictions).
    cases = [
        ("stable", set(), True, (1, set())),
        ("withdrawn", {"approval"}, False, (1, set())),
        ("new restriction", {"limit"}, True, (1, {"limit"})),
        ("new page unreadable", {"limit"}, True, None),
        ("unchanged page unreadable", set(), True, None),
        ("cached page", {"limit"}, True, (0, set())),
        ("changed generation", {"limit"}, True, (2, set())),
        ("outside scope", {"other project"}, True, (1, {"other project"})),
        ("silent omission", {"limit"}, True, (1, set())),
    ]
    totals = Counter()
    for label, complete, approval, page in cases:
        valid = not complete.intersection({"approval", "limit"})
        indexed = approval and page is not None and page[0] == 1 and "limit" not in page[1]
        for rule, permitted in (("named", approval), ("indexed", indexed)):
            if permitted != valid:
                totals[rule, "held" if valid else "released"] += 1
        print(label, "valid", valid, "named", approval, "inventory", indexed)
    check_counts = {("named", "released"): 5, ("indexed", "released"): 1,
                    ("indexed", "held"): 1}
    verify(totals == check_counts, totals)


if __name__ == "__main__":
    decision_table()
    inventory()
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        compare(root)
        recovery(root)
        boundary(root / "boundary")
