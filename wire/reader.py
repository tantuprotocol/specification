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


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("usage: python3 -ISB reader.py < frames.bin > actual.jsonl")
    for verdict, reason in stream(sys.stdin.buffer):
        reply = json.dumps(dict(verdict=verdict, reason=reason), separators=(",", ":"))
        sys.stdout.buffer.write(reply.encode("ascii") + b"\n")
