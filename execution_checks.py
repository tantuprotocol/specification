"""Executable examples for tantu/2026-12-29. Run with Python 3.9 or later."""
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


if __name__ == "__main__":
    main()
