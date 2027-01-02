"""Tantu Research | A fresh agent takes over | companion 2.0
Python 3.10+, SQLite. Simulations and local databases use temporary files.
Add --published to stage a real document update offline after downloading public data.
"""
import json
import multiprocessing as mp
import sqlite3
import sys
import tempfile
from hashlib import sha256
from pathlib import Path
from itertools import product, combinations
from collections import Counter


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def combination():
    # A fictional batch editor. The product must fit the stated budget.
    print("Batch / bytes per item / total / fits")
    for count, size in product((3, 5), (10, 16)):
        fits = count * size <= 64
        check(fits == ((count, size) != (5, 16)), (count, size))
        print(count, size, count * size, fits)


def outcomes():
    # Both worlds give the replacement the same old instruction and no reply.
    # The ledger is authoritative here: committed effect and result are atomic.
    for policy in ("repeat", "skip", "wait", "ledger"):
        totals = Counter()
        for committed in (False, True):
            evidence = "present" if committed else "absent"
            action = policy
            if action == "ledger":
                action = "skip" if evidence == "present" else "repeat"
            if action == "wait":
                totals["unresolved"] += 1
                continue
            effects = int(committed) + int(action == "repeat")
            totals[("missing", "once", "duplicate")[effects]] += 1
        print(policy, dict(totals))
        check(totals == {
            "repeat": {"once": 1, "duplicate": 1},
            "skip": {"missing": 1, "once": 1},
            "wait": {"unresolved": 2},
            "ledger": {"once": 2},
        }[policy], policy)
    # A stale read after a commit is indistinguishable from real absence.
    committed, reported = True, "absent"
    check(int(committed) + int(reported == "absent") == 2, "stale record")
    print("Stale absence after a commit permits a duplicate.")


def races():
    # Two workers, read R and commit C in program order. All linear extensions.
    results = Counter()
    for slots in combinations(range(4), 2):
        owners = ["A" if t in slots else "B" for t in range(4)]
        for policy in ("check_then_write", "check_again_at_commit"):
            authorized = {}
            effects = 0
            trace = []
            for owner in owners:
                if owner not in authorized:
                    trace.append(owner + "R")
                    authorized[owner] = (effects == 0)
                else:
                    trace.append(owner + "C")
                    if authorized[owner] and (policy == "check_then_write" or effects == 0):
                        effects += 1
            print(policy, " ".join(trace), effects)
            results[policy, effects] += 1
    check(results == {("check_then_write", 1): 2, ("check_then_write", 2): 4,
                      ("check_again_at_commit", 1): 6}, results)


def projections():
    # Four independent checks over two toy input fields.
    tests = [
        ({"content"}, lambda d: d["content"] >= 1),
        ({"content"}, lambda d: d["content"] <= 4),
        ({"limit"}, lambda d: d["limit"] > 0),
        ({"limit"}, lambda d: d["limit"] <= 8),
    ]
    old = {"content": 2, "limit": 5}
    cached = [f(old) for _, f in tests]
    updated = dict(old, content=6)
    full = [f(updated) for _, f in tests]
    for drop in (False, True):
        mask = ["content" in deps and not (drop and i == 1)
                for i, (deps, _) in enumerate(tests)]
        actual = [f(updated) if mask[i] else cached[i] for i, (_, f) in enumerate(tests)]
        print("edge omitted", drop, "rerun", sum(mask), "result", actual, "reference", full)
        check((actual != full) == drop and all(actual) == drop, "projection control")


def scheduled_writes(path):
    # Two independent connections. Order calls explicitly instead of assuming
    # that the scheduler will happen to hit a dangerous interleaving.
    handles = [sqlite3.connect(path, isolation_level=None) for _ in range(2)]
    handles[0].execute("CREATE TABLE result(n INTEGER)")
    handles[0].execute("INSERT INTO result VALUES (0)")
    results = Counter()
    for mode in ("read_only_guard", "conditional_update"):
        for slots in combinations(range(4), 2):
            handles[0].execute("UPDATE result SET n=0")
            reads = {}
            for tick in range(4):
                who = int(tick not in slots)
                con = handles[who]
                if who not in reads:
                    reads[who] = con.execute("SELECT n FROM result").fetchone()[0]
                elif reads[who] == 0:
                    query = "UPDATE result SET n=n+1"
                    if mode == "conditional_update":
                        query += " WHERE n=0"
                    con.execute(query)
            with sqlite3.connect(path) as observer:
                count = observer.execute("SELECT n FROM result").fetchone()[0]
            observer.close()
            results[mode, count] += 1
    for handle in handles:
        handle.close()
    print("Observed SQLite totals", results)
    check(results == {("read_only_guard", 1): 2, ("read_only_guard", 2): 4,
                      ("conditional_update", 1): 6}, results)


# Immutable public document editions, pinned to the published checksum lists.
# This verifies byte identity relative to these lists. It cannot verify authorship.
PINS = {
    "2026-12-28": "2f9c4e7be8345645857e29e3a2f3a6de53da65e99011c68f1c0f19219c5ea549",
    "2026-12-29": "f0622c8e6fd91ef3d18897f869679b32469257f91cd86eeefafdf459131a9211",
    "2026-12-30": "031072b9a2b227e91a8bc909a66b956fbce24c5b6bce9fce7796cac2112a344d"
}
BASE = "https://tantuprotocol.org/versions/"


def read_public(version, name):
    from urllib.request import build_opener, HTTPRedirectHandler

    class FixedOrigin(HTTPRedirectHandler):
        def redirect_request(self, *args, **kwargs):
            return None

    from urllib.error import HTTPError, URLError
    import re
    check(re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9.\-]{0,90}", name), name)
    print("Checking", version, name, flush=True)
    for attempt in range(2):
        try:
            with build_opener(FixedOrigin).open(BASE + version + "/" + name, timeout=45) as response:
                body = response.read(2_000_001)
                check(response.status == 200 and len(body) <= 2_000_000, name)
                return body
        except HTTPError:
            raise
        except (TimeoutError, URLError):
            if attempt:
                raise


def fetch(version):
    manifest = read_public(version, "SHA256SUMS.txt")
    check(sha256(manifest).hexdigest() == PINS[version], "unexpected public manifest")
    result = {}
    for line in manifest.decode("ascii").splitlines():
        expected, name = line.split()
        check(name not in result, "duplicate path")
        data = read_public(version, name)
        check(sha256(data).hexdigest() == expected, name)
        result[name] = data
    return result


def checks(project, wanted):
    # Each rule reads its declared inputs. The fourth spans the entire bundle.
    return {name: sha256(project[name]).hexdigest() == wanted[name] for name in wanted} | {
        "bundle": all(sha256(project[k]).hexdigest() == wanted[k] for k in wanted)}


def save_draft(folder, old, new, pending):
    folder.mkdir()
    project = dict(new)
    project[pending] = old[pending]
    wanted = {k: sha256(v).hexdigest() for k, v in new.items()}
    for name, blob in project.items():
        (folder / name).write_bytes(blob)
    (folder / "next").write_bytes(new[pending])
    (folder / "job").write_text(json.dumps([pending, wanted, checks(project, wanted)]))


def resume(folder):
    # Only the folder is passed to this new interpreter. No network call here.
    pending, wanted, previous = json.loads((folder / "job").read_text())
    fresh = (folder / "next").read_bytes()
    check(sha256(fresh).hexdigest() == wanted[pending], "wrong staged file")
    (folder / pending).write_bytes(fresh)
    results = {}
    for drop in (False, True):
        selected = dict(previous)
        selected[pending] = sha256((folder / pending).read_bytes()).hexdigest() == wanted[pending]
        if not drop:
            selected["bundle"] = all(sha256((folder / k).read_bytes()).hexdigest() == wanted[k]
                                     for k in wanted)
        results["omitted" if drop else "declared"] = selected
    (folder / "outcome").write_text(json.dumps(results))


def launch(fn, *args):
    process = mp.get_context("spawn").Process(target=fn, args=args)
    process.start()
    process.join(30)
    check(process.exitcode == 0, "child did not complete")


def handoff(root, old, new):
    check(set(old) == set(new) and len(new) == 3, "expected three files")
    for i, pending in enumerate(sorted(new)):
        check(old[pending] != new[pending], "unchanged candidate")
        draft = root / str(i)
        launch(save_draft, draft, old, new, pending)
        launch(resume, draft)
        results = json.loads((draft / "outcome").read_text())
        # The parent uses direct byte comparison to an independent retained copy.
        reference = {name: (draft / name).read_bytes() == v for name, v in new.items()}
        reference["bundle"] = all(reference.values())
        check(all(reference.values()) and results["declared"] == reference, pending)
        wrong = [k for k in reference if results["omitted"][k] != reference[k]]
        check(wrong == ["bundle"] and not results["omitted"]["bundle"], wrong)
        print(pending, "bytes match, 2 recomputed, 2 reused, omitted link left a stale failure")


if __name__ == "__main__":
    combination()
    outcomes()
    races()
    projections()
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        scheduled_writes(root / "db")
        if "--published" in sys.argv:
            handoff(root, fetch("2026-12-29"), fetch("2026-12-30"))
        else:
            print("Synthetic files only. Add --published for actual release files.")
            handoff(root, {"a": b"1", "b": b"2", "c": b"3"}, {"a": b"4", "b": b"5", "c": b"6"})
