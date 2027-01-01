# SPDX-License-Identifier: Apache-2.0
"""Executable examples for tantu/2026-12-30. Run with Python 3.9 or later."""
from dataclasses import dataclass, replace
from enum import Enum, auto
from unittest import TestCase, main


class Check(Enum):
    HIT = auto()
    MISS = auto()
    UNKNOWN = auto()


class Hold(Exception):
    pass


@dataclass(frozen=True)
class Binding:
    observation: str
    purpose: str
    epoch: int
    selection: tuple


def read_batch(bound, live, requests, direct, prove):
    """A fixed, synthetic read model. The host supplies every callback.

    The same actor, model, action and scope are fixed throughout this example.
    Results are immutable (effect, reply, reason) tuples. No network or writes.
    """
    def require_live():
        if live() != bound:
            raise Hold()

    require_live()
    completed = {}
    answers = []
    for key, independent, prior in requests:
        require_live()
        if independent:
            result = direct(key)
        elif key in completed:
            result = completed[key]
        elif prior is None:
            result = direct(key)
        else:
            evidence = prove(key, prior)
            require_live()
            if evidence is Check.HIT:
                result = prior
            elif evidence is Check.MISS:
                result = direct(key)
            else:
                raise Hold()
        require_live()
        if result is None:
            raise Hold()
        if not independent:
            completed[key] = result
        answers.append(result)
    require_live()
    return tuple(answers)


class Examples(TestCase):
    def setUp(self):
        self.bound = Binding("first", "review", 1, (1, 0, 1))
        self.live = self.bound
        self.calls = []
        self.answer = ("none", "hold", "missing")
        self.request = ("same", False, None)

    def direct(self, key):
        self.calls.append(key)
        return self.answer

    def run_batch(self, requests, prove=None):
        return read_batch(self.bound, lambda: self.live, requests, self.direct, prove)

    def test_duplicate_and_new_batch(self):
        self.assertEqual(self.run_batch([self.request] * 2), (self.answer,) * 2)
        self.assertEqual(len(self.calls), 1)
        self.run_batch([self.request])
        self.assertEqual(len(self.calls), 2)

    def test_independent(self):
        self.run_batch([self.request, ("same", True, self.answer)])
        self.assertEqual(len(self.calls), 2)

    def test_hit(self):
        a = self.run_batch([("same", False, self.answer)], lambda *_: Check.HIT)
        self.assertEqual(a, (self.answer,))
        self.assertEqual(self.calls, [])

    def test_same_reply_different_reason(self):
        prior = ("none", "hold", "coverage")
        a = self.run_batch([("same", False, prior)], lambda *_: Check.MISS)
        self.assertEqual(a, (self.answer,))
        self.assertEqual(len(self.calls), 1)

    def test_inconclusive(self):
        with self.assertRaises(Hold):
            self.run_batch([("same", False, self.answer)], lambda *_: Check.UNKNOWN)
        self.assertEqual(self.calls, [])

    def test_grant_snapshot_or_selection_changes(self):
        for delta in (dict(epoch=2), dict(observation="other"),
                      dict(purpose="publish"), dict(selection=(0, 1, 1))):
            self.live = self.bound
            def change(*_):
                self.live = replace(self.bound, **delta)
                return Check.HIT
            with self.assertRaises(Hold):
                self.run_batch([("same", False, self.answer)], change)
        self.assertEqual(self.calls, [])


# Offline compilation for an authorized keeper. A reader receives no state ID.
# The action is a pure comparison. The permission bit is shared and current.
states = ((False, False), (False, True), (True, False), (True, True))


def compare(access, matches):
    if not access:
        return ("none", "deny", "access")
    return ("none", "report", "match" if matches else "mismatch")


def common(outcomes):
    answers = set(outcomes)
    if len(answers) != 1:
        raise Hold()
    return answers.pop()


def compile_read(access):
    # Both branches are planned offline. Only the known access bit selects one.
    if type(access) is not bool:
        raise Hold()
    group = {m: compare(a, m) for a, m in states if a == access}
    if len(set(group.values())) == 1:
        return common(group.values()), None
    return None, group


def evaluate(access, live, authorized_probe):
    # live checks the complete binding, including the authority epoch.
    if live() is not True:
        raise Hold()
    answer, table = compile_read(access)
    if table is not None:
        if authorized_probe is None or live() is not True:
            raise Hold()
        bit = authorized_probe()
        if type(bit) is not bool:
            raise Hold()
        answer = table[bit]
    if live() is not True:
        raise Hold()
    return answer


def future_classes():
    # Compare leaves the state unchanged. Grant and revoke set access,
    # have fixed replies and preserve the comparison bit.
    blocks = (0,) * len(states)
    while True:
        ids = {}
        refined = []
        for i, (a, m) in enumerate(states):
            key = (compare(a, m), blocks[i], blocks[states.index((True, m))],
                   blocks[states.index((False, m))])
            refined.append(ids.setdefault(key, len(ids)))
        if tuple(refined) == blocks:
            return blocks
        blocks = tuple(refined)


class ActionRule(TestCase):
    def test_all_states(self):
        calls = []
        for access, bit in states:
            def probe():
                calls.append((access, bit))
                return bit
            self.assertEqual(evaluate(access, lambda: True, probe), compare(access, bit))
        self.assertEqual(calls, [(True, False), (True, True)])

    def test_future_split(self):
        self.assertEqual(len({compare(*s) for s in states}), 3)
        self.assertEqual(future_classes(), (0, 1, 2, 3))
        self.assertEqual(compare(False, True), compare(False, False))
        self.assertNotEqual(compare(True, True), compare(True, False))

    def test_no_guess(self):
        for outcomes in ([], [compare(True, False), compare(True, True)]):
            with self.assertRaises(Hold):
                common(outcomes)
        for access, probe in ((None, None), (True, None), (True, lambda: None)):
            with self.assertRaises(Hold):
                evaluate(access, lambda: True, probe)

    def test_changed_binding(self):
        live = iter([True, True, False])
        with self.assertRaises(Hold):
            evaluate(True, lambda: next(live), lambda: True)


def independent(rows, starts, actions, valid):
    """Exhaustive, offline check for distinct, once-only action IDs.

    Each action promises its outcome at the starting state. The finite
    transition is atomic. A caller separately establishes complete coverage,
    current grants, conflict scope, independent review and retry identity.
    This check grants no authority. False requests coordination or a hold.
    """
    if not starts or not actions or len(set(actions)) != len(actions):
        return False
    for start in starts:
        if start not in valid:
            return False
        promised = {a: rows[start][a][1:] for a in actions}
        todo = [(start, frozenset(actions))]
        # Use exact states here. A verified future quotient may be coarser.
        reached = {}
        seen = set()
        while todo:
            state, remaining = todo.pop()
            if reached.setdefault(remaining, state) != state:
                return False
            if (state, remaining) in seen:
                continue
            seen.add((state, remaining))
            for a in remaining:
                transition = rows[state][a]
                after = transition[0]
                if after not in valid or transition[1:] != promised[a]:
                    return False
                todo.append((after, remaining - {a}))
    return True


def minimal_conflicts(rows, starts, actions, valid):
    """Offline only. All orders and subsets are possible in this example."""
    from itertools import combinations
    if not starts or not actions or len(set(actions)) != len(actions):
        raise Hold()
    found = []
    for size in range(1, len(actions) + 1):
        for group in combinations(actions, size):
            # Any failing prefix remains possible in a superset.
            if any(witness.issubset(group) for witness in found):
                continue
            if not independent(rows, starts, group, valid):
                found.append(frozenset(group))
    return found


def retirement_model(n):
    # Nonempty masks are the only valid states. Removing the final copy
    # returns a refusal. No action grants access to any other worker.
    rows = {}
    for mask in range(1, 1 << n):
        row = []
        for i in range(n):
            bit = 1 << i
            if not mask & bit:
                row.append((mask, "none", "absent"))
            elif mask == bit:
                row.append((mask, "none", "last"))
            else:
                row.append((mask ^ bit, "retire", "ok"))
        rows[mask] = row
    return rows


class Coordination(TestCase):
    def test_pairs_do_not_cover_a_batch(self):
        rows = retirement_model(3)
        for pair in ((0, 1), (0, 2), (1, 2)):
            self.assertTrue(independent(rows, [7], pair, set(rows)))
        self.assertFalse(independent(rows, [7], (0, 1, 2), set(rows)))
        self.assertFalse(independent(rows, [7, 3], (0, 1), set(rows)))

    def test_discover_conflicts(self):
        rows = retirement_model(3)
        for starts, expected in [([7], [{0, 1, 2}]), ([7, 3], [{0, 1}]),
                                 ([3, 5, 6], [{0, 1}, {0, 2}, {1, 2}])]:
            self.assertEqual(minimal_conflicts(rows, starts, (0, 1, 2), set(rows)), expected)
        with self.assertRaises(Hold):
            minimal_conflicts(rows, [], (0, 1), set(rows))

    def test_every_nonempty_subset(self):
        count = 0
        for n in range(1, 10):
            rows = retirement_model(n)
            valid = set(rows)
            for mask in rows:
                group = mask
                while group:
                    actions = tuple(i for i in range(n) if group & (1 << i))
                    # Independent oracle. At least one unrequested copy must
                    # remain unless this is the sole worker refusing alone.
                    expected = bool(mask & ~group) or len(actions) == 1
                    self.assertEqual(independent(rows, [mask], actions, valid), expected)
                    count += 1
                    group = (group - 1) & mask
        self.assertEqual(count, sum(3**n - 2**n for n in range(1, 10)))

    def test_outcome_includes_reason(self):
        rows = {0: [(1, "change", "ok"), (0, "none", "pending")],
                1: [(1, "change", "ok"), (1, "none", "done")]}
        self.assertFalse(independent(rows, [0], [0, 1], {0, 1}))
        self.assertFalse(independent(rows, [0], [0], {0}))
        self.assertFalse(independent(rows, [], [0], {0, 1}))
        self.assertFalse(independent(rows, [0], [0, 0], {0, 1}))

    def test_same_replies_different_future(self):
        # Two assignments each report success but their final values differ.
        rows = {i: [(0, "write0", "ok"), (1, "write1", "ok"), (i, "read", i)]
                for i in (0, 1)}
        self.assertFalse(independent(rows, [0], [0, 1], {0, 1}))

    def test_all_two_worker_schedules(self):
        from itertools import combinations, permutations, product
        import sqlite3
        from pathlib import Path
        from tempfile import TemporaryDirectory
        orders = [o for o in permutations("aAbB")
                  if all(o.index(k) < o.index(k.upper()) for k in "ab")]
        with TemporaryDirectory() as directory:
            db = [sqlite3.connect(Path(directory) / "copies.db", isolation_level=None)
                  for _ in range(2)]
            try:
                db[0].execute("CREATE TABLE item (live INTEGER, epoch INTEGER)")
                read = "SELECT live FROM item"
                for guarded in (False, True):
                    failures = total = 0
                    sql = "UPDATE item SET live=live & ? WHERE epoch=1 AND (live & ?) != 0"
                    if guarded:
                        sql += " AND (live & ?) != 0"
                    for start, pair, order in product(range(1, 8), combinations((1, 2, 4), 2), orders):
                        db[0].execute("DELETE FROM item")
                        db[0].execute("INSERT INTO item VALUES (?,1)", (start,))
                        ready = {}
                        serial = start
                        for event in order:
                            i = int(event.lower() == "b")
                            bit = pair[i]
                            if event.islower():
                                view = db[i].execute(read).fetchone()[0]
                                ready[i] = bool(view & bit and view & ~bit)
                            else:
                                args = (~bit, bit, ~bit) if guarded else (~bit, bit)
                                changed = db[i].execute(sql, args).rowcount if ready[i] else 0
                                if guarded:
                                    can = bool(serial & bit and serial & ~bit)
                                    self.assertEqual(changed, int(can))
                                    if can:
                                        serial &= ~bit
                                    self.assertEqual(db[i].execute(read).fetchone()[0], serial)
                        total += 1
                        failures += db[0].execute(read).fetchone()[0] == 0
                    self.assertEqual((total, failures), (126, 0 if guarded else 12))
                db[0].execute("UPDATE item SET live=3,epoch=2")
                self.assertEqual(db[1].execute(sql, (~1, 1, ~1)).rowcount, 0)
                db[0].execute("UPDATE item SET epoch=3")
                self.assertEqual(db[1].execute(sql, (~1, 1, ~1)).rowcount, 0)
            finally:
                for connection in db:
                    connection.close()


if __name__ == "__main__":
    main()
