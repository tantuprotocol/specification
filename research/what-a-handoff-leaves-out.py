"""Tantu Research | What a handoff leaves out | companion 2.0
Run with Python 3.10+. Synthetic suite offline. Use --published for the live archive test.
Reads public files as data only. No third-party dependencies.
"""
import sys
from hashlib import sha256
from collections import Counter
from itertools import combinations, product

RULES = ("scope", "review", "license", "window", "funding", "region", "consent")


def classify(terms, reference):
    if reference is None or not terms:
        return "hold"
    if terms == reference:
        return "exact"
    remaining = iter(reference)
    if all(term in remaining for term in terms):
        return "omission"
    return "hold"


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def evaluate():
    rows = [dict(zip(RULES, row)) for row in product((False, True), repeat=7)]
    counts = Counter()
    print("kept | variants | false accepts per shortened rule | false accepts total")
    for size in range(8):
        variants = list(combinations(RULES, size))
        errors = []
        for terms in variants:
            label = classify(terms, RULES)
            counts[label] += 1
            if label != "omission":
                continue
            wrong = 0
            for state in rows:
                oracle = all(state.values())
                naive = all(state[key] for key in terms)
                wrong += int(naive and not oracle)
            check(wrong == 2 ** (7 - size) - 1, (terms, wrong))
            # Recover by taking the reviewed authority in its original order.
            missing = [k for k in RULES if k not in terms]
            restored = list(terms)
            for k in missing:
                restored.insert(RULES.index(k), k)
            check(tuple(restored) == RULES, "repair")
            check(all(all(state[k] for k in restored) == all(state.values())
                      for state in rows), "semantics after repair")
            errors.append(wrong)
            check(classify(terms, None) == "hold", "reference missing")
        if errors:
            print(size, len(errors), errors[0], sum(errors))
            counts["errors"] += sum(errors)
    check(counts == {"exact": 1, "omission": 126, "hold": 1, "errors": 1932}, counts)
    print(dict(counts))
    controls = []
    for i, j in combinations(range(7), 2):
        terms = list(RULES)
        terms[i], terms[j] = terms[j], terms[i]
        controls.append(tuple(terms))
    for i in range(7):
        controls.extend([RULES[:i] + ("unreviewed",) + RULES[i + 1:],
                         RULES[:i] + (RULES[i],) + RULES[i:]])
    check(len(controls) == 35, "control count")
    check(all(classify(c, RULES) == "hold" for c in controls), "mutation accepted")
    print("Held all 35 changes outside the omission model.")
    # If the authority itself omits consent, matching it gives no warning.
    short = RULES[:-1]
    state = {k: k != "consent" for k in RULES}
    check(classify(short, short) == "exact", "wrong reference example")
    check(all(state[k] for k in short) and not all(state.values()), "counterexample")
    print("Incomplete reference: exact match, unsafe decision.")


def challenge():
    # Oracle built by deletion masks. It never calls classify().
    pool = RULES + ("unreviewed",)
    subsequences = {tuple(v for i, v in enumerate(RULES) if mask & (1 << i))
                    for mask in range(1, 128)}
    scores = Counter()
    for size in range(1, 6):
        for terms in product(pool, repeat=size):
            expected = "omission" if terms in subsequences else "hold"
            check(classify(terms, RULES) == expected, terms)
            scores[expected] += 1
    print("Ordered strings of lengths 1..5, with repeats and foreign terms", dict(scores))
    check(scores["omission"] == 119 and sum(scores.values()) == 37448, scores)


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


def reconstruct(initial, changes):
    state = dict(initial)
    views = [dict(state)]
    for delta in changes:
        for name, digest in delta.items():
            if digest is None:
                del state[name]
            else:
                state[name] = digest
        views.append(dict(state))
    return views


def archive():
    # Reconstruct manifest-scoped identities. Never import downloaded files.
    snapshots = []
    for version in PINS:
        data = fetch(version)
        snapshots.append({k: sha256(v).hexdigest() for k, v in data.items()})
        print(version, "verified files", len(data), "bytes", sum(map(len, data.values())))
    changes = []
    for earlier, later in zip(snapshots, snapshots[1:]):
        keys = earlier.keys() | later.keys()
        delta = {k: later.get(k) for k in keys if earlier.get(k) != later.get(k)}
        changes.append(delta)
        print("adds, removals, replacements", len(later.keys() - earlier.keys()),
              len(earlier.keys() - later.keys()), len(earlier.keys() & delta.keys() & later.keys()))
    check(reconstruct(snapshots[0], changes) == snapshots, "round trip")
    masked = rejected = 0
    for step, delta in enumerate(changes):
        for key in delta:
            altered = [dict(d) for d in changes]
            del altered[step][key]
            replay = reconstruct(snapshots[0], altered)
            rejected += int(replay != snapshots)
            masked += int(replay[-1] == snapshots[-1])
    print("single omissions caught with all snapshots", rejected,
          "missed with final snapshot alone", masked)
    check([len(d) for d in changes] == [15, 3] and (rejected, masked) == (18, 3), "replay")


if __name__ == "__main__":
    evaluate()
    challenge()
    if "--published" in sys.argv:
        archive()
    else:
        print("Archive replay skipped. Add --published to verify public release files.")
