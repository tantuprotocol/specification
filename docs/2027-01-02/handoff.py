# SPDX-License-Identifier: Apache-2.0
# Copyright SILT LLC
"""Run the Tantu handoff tutorial with Python 3.10+ and SQLite.

Two local processes stand in for agents. All values, including identities,
grants, approvals and review evidence, are synthetic. The caller and receiving
host share a machine. The host owns the state and uses one transaction.
"""
import argparse
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import subprocess
import tempfile

# Reader functions from the published Tantu file update kit.
# SPDX-License-Identifier: Apache-2.0
"""Offline implementation of the Tantu 2026-12-28 proposal and local frame.
The default command reads a binary stream. It has no fixture or oracle inputs.
"""
import hashlib
import json
import re
import sys

LIMIT = 131072
PROFILE = "tantu/2026-12-28"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,95}")
HEX = re.compile(r"[a-f0-9]{64}")


def require(test):
    if not test:
        raise ValueError("invalid input")


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result)
        result[key] = value
    return result


def exact_number(token):
    # A number can occur only as a positive revision. JSON has checked syntax.
    # Work on the decimal digits, never a float or a large power of ten.
    require(not token.startswith("-"))
    significand, _, exponent = token.lower().partition("e")
    whole, _, fraction = significand.partition(".")
    digits = (whole + fraction).lstrip("0")
    require(digits)
    exp = exponent.lstrip("+-").lstrip("0") or "0"
    require(len(exp) <= len(str(len(significand) + 10)))
    power = (-1 if exponent.startswith("-") else 1) * int(exp) - len(fraction)
    width = len(digits) + power
    require(1 <= width <= 10)
    if power < 0:
        require(not digits[width:].strip("0"))
    value = int(digits[:width].ljust(width, "0"))
    require(1 <= value <= 2147483647)
    return value


def bad_constant(token):
    raise ValueError("non-JSON constant")


def parse(raw):
    require(type(raw) is bytes and not raw.startswith(b"\xef\xbb\xbf"))
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                      parse_int=exact_number, parse_float=exact_number,
                      parse_constant=bad_constant)


def fields(obj, keys):
    require(type(obj) is dict and obj.keys() == set(keys.split()))


def identifier(value):
    require(type(value) is str and ID.fullmatch(value))


def digest(value, nullable=False):
    if not (nullable and value is None):
        require(type(value) is str and HEX.fullmatch(value))


def pin(obj):
    fields(obj, "revision version manifest")
    require(type(obj["revision"]) is int and 1 <= obj["revision"] <= 2147483647)
    identifier(obj["version"])
    digest(obj["manifest"])


def aliases(obj, least, most, nullable=False):
    require(type(obj) is dict and least <= len(obj) <= most)
    for key, value in obj.items():
        identifier(key)
        digest(value, nullable)


def validate_proposal(p):
    fields(p, "work spec request base reads writes checks decisions change")
    require(p["spec"] == PROFILE)
    identifier(p["work"])
    identifier(p["request"])
    pin(p["base"])
    digest(p["change"])
    aliases(p["writes"], 1, 64, True)
    aliases(p["reads"], 0, 64)
    require(p["reads"].keys().isdisjoint(p["writes"]))
    for key in ("checks", "decisions"):
        aliases(p[key], 1, 64)
    return p


def proposal(raw):
    """Standalone JSON text. A local frame must fail this entry point."""
    return validate_proposal(parse(raw))


def validate_observation(n):
    fields(n, "work head access effect coverage record candidate assets decisions checks")
    identifier(n["work"])
    pin(n["head"])
    require(n["access"] in ("granted", "denied", "unknown"))
    require(n["coverage"] in ("complete", "unknown"))
    require(n["effect"] in ("none", "unknown", "committed"))
    digest(n["record"], True)
    require((n["record"] is not None) == (n["effect"] == "committed"))
    digest(n["candidate"], True)
    for key in ("assets", "decisions", "checks"):
        aliases(n[key], 0, 256, key == "assets")


def binding(p, staged):
    """Return the exact section 5 bytes, or None for incomplete outputs."""
    validate_proposal(p)
    if (type(staged) is not dict or staged.keys() != p["writes"].keys()
            or any(type(value) is not bytes for value in staged.values())):
        return None
    target = {key: hashlib.sha256(value).hexdigest() for key, value in staged.items()}
    base = [p["base"][k] for k in ("revision", "version", "manifest")]
    items = [p["spec"], p["work"], p["request"], base]
    for mapping in (p["reads"], p["writes"], p["decisions"], p["checks"], target):
        items.append([[key, mapping[key]] for key in sorted(mapping)])
    # The validated alphabet is entirely ASCII and needs no escapes.
    return json.dumps(items, separators=(",", ":")).encode("ascii")


def evaluate(p, n):
    validate_proposal(p)
    validate_observation(n)
    if n["work"] != p["work"]:
        return "reject", "scope"
    if n["access"] == "denied":
        return "reject", "revoked"
    if n["access"] == "unknown":
        return "hold", "access"
    if n["effect"] == "unknown":
        return "hold", "effect"
    if n["effect"] == "committed":
        if n["record"] == p["change"]:
            return "replay", "committed"
        return "reject", "request_reused"
    if n["candidate"] is None:
        return "hold", "candidate"
    if n["candidate"] != p["change"]:
        return "reject", "changed"
    if n["coverage"] != "complete":
        return "hold", "coverage"
    groups = ((p["writes"], n["assets"], "target"),
              (p["reads"], n["assets"], "input"),
              (p["decisions"], n["decisions"], "decision"),
              (p["checks"], n["checks"], "evidence"))
    if any(not old.keys() <= live.keys() for old, live, _ in groups):
        return "hold", "missing"
    for old, live, why in groups:
        if any(live[key] != value for key, value in old.items()):
            return "hold", why
    if p["base"] != n["head"]:
        return "recheck", "head"
    return "ready", "current"


def line(raw):
    """One local frame. Its delimiter, if any, has already been consumed."""
    try:
        require(b"\n" not in raw and len(raw) - int(raw.endswith(b"\r")) <= LIMIT)
        frame = parse(raw)
        fields(frame, "proposal now")
        return evaluate(frame["proposal"], frame["now"])
    except (ValueError, RecursionError, OverflowError):
        return "reject", "invalid"


def stream(source):
    # Reserve space for one trailing CR and the LF delimiter. Discard the
    # remainder of an overlong record without consuming the next record.
    while True:
        block = source.readline(LIMIT + 2)
        if not block:
            return
        if len(block) == LIMIT + 2 and not block.endswith(b"\n"):
            while block and not block.endswith(b"\n"):
                block = source.readline(LIMIT + 2)
            yield "reject", "invalid"
        else:
            yield line(block.removesuffix(b"\n"))

# Tutorial host. Only the code below models storage and interruptions.
def digest_of(value):
    return hashlib.sha256(value).hexdigest()


def pin_for(files, revision):
    data = "".join(f"{k}={digest_of(files[k])}\n" for k in sorted(files))
    return dict(revision=revision, version=f"build-{revision}",
                manifest=digest_of(data.encode("ascii")))


def submit():
    """Create the published edit-1 handoff without consulting live state."""
    original = {"brief": b"Test project", "page": b"Version 1"}
    staged = {"page": b"Version 2", "preview": b"Preview V2\n"}
    p = dict(work="docs", request="edit-1", spec=PROFILE, base=pin_for(original, 1),
             reads={"brief": digest_of(original["brief"])},
             writes={"page": digest_of(original["page"]), "preview": None},
             checks={"editorial": digest_of(b"style v1 pass")},
             decisions={"policy": digest_of(b"rule v1")}, change="0" * 64)
    p["change"] = digest_of(binding(p, staged))
    return dict(proposal=p, staged={k: v.hex() for k, v in staged.items()})


def prepare(db):
    db.executescript("""
        CREATE TABLE files(name TEXT PRIMARY KEY, value BLOB);
        CREATE TABLE state(head TEXT);
        CREATE TABLE grants(actor TEXT PRIMARY KEY, access INTEGER, disclose INTEGER);
        CREATE TABLE approvals(actor TEXT, work TEXT, request TEXT, change TEXT);
        CREATE TABLE receipts(work TEXT, request TEXT, change TEXT, prior TEXT,
                              successor TEXT, outputs TEXT, PRIMARY KEY(work, request));
    """)
    files = {"brief": b"Test project", "page": b"Version 1"}
    db.executemany("INSERT INTO files VALUES (?,?)", files.items())
    db.execute("INSERT INTO state VALUES (?)", (json.dumps(pin_for(files, 1)),))
    db.executemany("INSERT INTO grants VALUES (?,1,1)", [("A",), ("B",)])
    # The fixture's independent approval covers only actor A and this change.
    db.execute("INSERT INTO approvals VALUES ('A','docs','edit-1',?)",
               ("f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b",))
    db.commit()


def receive(db, actor, handoff, lose_reply=False):
    p = validate_proposal(handoff["proposal"])
    staged = {k: bytes.fromhex(v) for k, v in handoff["staged"].items()}
    with db:
        db.execute("BEGIN IMMEDIATE")
        access, disclose = db.execute("SELECT access, disclose FROM grants WHERE actor=?",
                                      (actor,)).fetchone()
        head = json.loads(db.execute("SELECT head FROM state").fetchone()[0])
        files = dict(db.execute("SELECT * FROM files"))
        record = db.execute("SELECT change, prior, successor, outputs FROM receipts "
                            "WHERE work='docs' AND request=?", (p["request"],)).fetchone()
        candidate = digest_of(binding(p, staged))
        now = dict(work="docs", access="granted" if access else "denied",
                   effect="committed" if record else "none",
                   record=record[0] if record else None, candidate=candidate,
                   coverage="complete", head=head,
                   assets={k: digest_of(files[k]) if k in files else None
                           for k in ("page", "brief", "preview")},
                   checks={"editorial": digest_of(b"style v1 pass")},
                   decisions={"policy": digest_of(b"rule v1")})
        verdict, reason = evaluate(p, now)
        output = {k: digest_of(v) for k, v in staged.items()}
        if not access or not disclose or p["work"] != "docs":
            print(actor, "unavailable", sep="  ")
            return
        if verdict == "replay":
            require(candidate == p["change"] == record[0])
            require(json.loads(record[1]) == p["base"] and json.loads(record[3]) == output)
            require(json.loads(record[2]) == pin_for({**files, **staged}, 2))
        elif verdict == "ready":
            approved = db.execute("SELECT 1 FROM approvals WHERE actor=? AND work=? "
                                  "AND request=? AND change=?",
                                  (actor, p["work"], p["request"], candidate)).fetchone()
            require(approved and head == pin_for(files, 1))
            successor = json.dumps(pin_for({**files, **staged}, 2))
            db.executemany("INSERT OR REPLACE INTO files VALUES (?,?)", staged.items())
            db.execute("UPDATE state SET head=?", (successor,))
            db.execute("INSERT INTO receipts VALUES (?,?,?,?,?,?)",
                       (p["work"], p["request"], candidate, json.dumps(head),
                        successor, json.dumps(output)))
        print(actor, verdict + "/" + reason, sep="  ", flush=True)
    if lose_reply:
        # SQLite committed. Simulate process loss before the caller receives confirmation.
        os._exit(42)


def agent(actor, changed):
    with closing(sqlite3.connect("host.db")) as db:
        path = Path("handoff.json")
        if actor == "A":
            path.write_text(json.dumps(submit()), encoding="utf-8")
            if changed:
                os._exit(41)
        receive(db, actor, json.loads(path.read_bytes()), lose_reply=actor == "A")


def run(changed, revoked):
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "host.db"
        with closing(sqlite3.connect(path)) as db:
            prepare(db)
        call = [sys.executable, "-ISB", str(Path(__file__).resolve()), "--actor"]
        first = subprocess.run(call + ["A"] + (["--changed"] if changed else []),
                               cwd=folder, timeout=20)
        require(first.returncode == (41 if changed else 42))
        print("A  no commit" if changed else "A  reply lost", flush=True)
        with closing(sqlite3.connect(path)) as db, db:
            if changed:
                db.execute("UPDATE files SET value=? WHERE name='brief'", (b"New brief",))
                pin = pin_for(dict(db.execute("SELECT * FROM files")), 2)
                db.execute("UPDATE state SET head=?", (json.dumps(pin),))
            if revoked:
                db.execute("UPDATE grants SET access=0 WHERE actor='B'")
        for _ in range(1 if changed or revoked else 2):
            subprocess.run(call + ["B"], cwd=folder, timeout=20, check=True)
        # Only the test harness can inspect all stored results.
        with closing(sqlite3.connect(path)) as db:
            files = dict(db.execute("SELECT * FROM files"))
            receipts = db.execute("SELECT * FROM receipts").fetchall()
            head = json.loads(db.execute("SELECT head FROM state").fetchone()[0])
            require(head == pin_for(files, 2))
            require(len(receipts) == (0 if changed else 1))
            if changed:
                require(files == {"brief": b"New brief", "page": b"Version 1"})
            else:
                require(files == {"brief": b"Test project", "page": b"Version 2",
                                  "preview": b"Preview V2\n"})
                work, request, change, prior, successor, outputs = receipts[0]
                p = submit()["proposal"]
                require((work, request, change) == ("docs", "edit-1", p["change"]))
                require(json.loads(prior) == p["base"] and json.loads(successor) == head)
                require(json.loads(outputs) == {k: digest_of(files[k]) for k in p["writes"]})
            print("Writes", len(receipts))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--changed", action="store_true", help="edit the brief before recovery")
    mode.add_argument("--revoked", action="store_true", help="withdraw B's access")
    cli.add_argument("--actor", choices=["A", "B"], help=argparse.SUPPRESS)
    args = cli.parse_args()
    if args.actor:
        agent(args.actor, args.changed)
    else:
        run(args.changed, args.revoked)
