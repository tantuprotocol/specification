# Four-state quickstart

A reviewer knows the requested setting `a`. An artifact contains the actual setting `b`. Both are Boolean. Return effect 0 and reply 1 for a mismatch, or reply 0 for a match. This is a pure read under `tantu/2026-12-30`.

## Choose an observation source

Column 0 transmits the setting (C), column 1 uses a retained value (M), and column 2 probes the artifact locally (K). The order names the cost to minimize first. With CMK, avoiding a message comes first and avoiding retention comes next. The winning mask is 4 because only column 2 is selected.

## Run the comparison

Copy this block into a Python 3 file and run it locally. It builds a valid synthetic input for each priority order. The state order is `00, 01, 10, 11`. Action zero compares the settings, action one resets the request in the model. The example tests all eight subsets for each read, then computes the four future blocks. It uses no network or model calls.

```python
from itertools import product

states = list(product((0, 1), repeat=2))
a, b = [list(v) for v in zip(*states)]
rows = [[[i, 0, x ^ y], [y, 1, 0]]
        for i, (x, y) in enumerate(states)]
case = dict(profile="tantu/2026-12-30", rows=rows, known=a,
            allow=[0, 1, 2, 3], goal=0, order="CMK",
            columns=[dict(kind=k, values=b, cost=int(k == "K"))
                     for k in "CMK"])

def rank(keys):
    codes = {}
    return [codes.setdefault(key, len(codes)) for key in keys]

def targets(model):
    goal, actions = model["goal"], model["rows"]
    if goal != "future":
        return [tuple(row[goal][1:]) for row in actions]
    blocks = [0] * len(actions)
    while True:
        refined = rank(tuple((effect, reply, blocks[nxt])
                             for nxt, effect, reply in row)
                       for row in actions)
        if blocks == refined:
            return blocks
        blocks = refined

def choose(model):
    # Only the two actions and three binary sources in this example.
    if (model["profile"] != "tantu/2026-12-30" or model["rows"] != rows
            or model["goal"] not in (0, 1, "future")
            or sorted(model["order"]) != sorted("CMK")
            or model["columns"] not in ([], case["columns"])):
        raise ValueError("Outside this four-state example")
    cols, known, allow = model["columns"], model["known"], model["allow"]
    if len(allow) != 4 or len(known) != 4:
        raise ValueError("Expected one code per state")
    target = targets(model)
    protected = {}
    for i, group in enumerate(allow):
        facts = (known[i], target[i]) + tuple(c["values"][i] for c in cols)
        if protected.setdefault(group, facts) != facts:
            return "HOLD"

    plans = []
    for mask in range(1 << len(cols)):
        selected = [c for j, c in enumerate(cols) if mask & (1 << j)]
        table = {}
        for i, value in enumerate(known):
            key = (value,) + tuple(c["values"][i] for c in selected)
            if table.setdefault(key, target[i]) != target[i]:
                break
        else:
            # Each source here has width or probe cost one.
            cost = [int(any(c["kind"] == k for c in selected)) for k in "CMK"]
            priority = tuple(cost["CMK".index(k)] for k in model["order"])
            plans.append((priority, mask, cost, table))
    if not plans:
        return "HOLD"
    _, mask, cost, table = min(plans)
    return mask, cost, table

for order, expected in (("MKC", 1), ("CKM", 2), ("CMK", 4)):
    model = dict(case, order=order)
    mask, cost, table = choose(model)
    assert mask == expected
    for x, y in states:
        assert table[x, y] == (0, x ^ y)
    assert table.get((1,), "HOLD") == "HOLD"  # Missing a required bit.
    print(order, mask, cost, table[1, 0])

_, _, keeper = choose(dict(case, goal="future"))
assert [keeper[s] for s in states] == [0, 1, 2, 3]
print("future", [keeper[s] for s in states])
assert choose(dict(case, allow=[0] * 4)) == "HOLD"
assert choose(dict(case, columns=[])) == "HOLD"
known_reply = [x ^ y for x, y in states]
assert choose(dict(case, known=known_reply))[0] == 0
print("protected split and missing source", "HOLD", "HOLD")
```

The three printed masks are 1, 2 and 4. Costs always appear in `[C, M, K]` order, even when the priority changes. The keeper prints `[0, 1, 2, 3]`. A forbidden distinction or a missing source gives `HOLD`. The first occurrences of `b` are zero then one, so the rank codes are the bits themselves. For `a = 1` and `b = 0`, every order should return effect zero and reply one. A required zero bit has a value. An absent bit cannot stand in for it.

The code is a small independent check of this fixture. It assumes the agreement and the authorized columns have already been validated. A production receiver must also enforce the profile’s checks for invalid models, expired authority, missing observations and impossible combinations.

## Check your implementation

The following input is the four-state case above. The expected output for the read is a pair of codes in the order effect, reply.

```json
{"profile": "tantu/2026-12-30",
 "rows": [[[0, 0, 0], [0, 1, 0]], [[1, 0, 1], [1, 1, 0]], [[2, 0, 1], [0, 1, 0]], [[3, 0, 0], [1, 1, 0]]],
 "known": [0, 0, 1, 1], "allow": [0, 1, 2, 3], "goal": 0, "order": "CMK",
 "columns": [
  {"kind": "C", "values": [0, 1, 0, 1], "cost": 0},
  {"kind": "M", "values": [0, 1, 0, 1], "cost": 0},
  {"kind": "K", "values": [0, 1, 0, 1], "cost": 1}
 ]
}
```

For `CMK`, expect mask 4 and cost `[0,0,1]`. For `MKC`, expect mask 1 and cost `[1,0,0]`. For `CKM`, expect mask 2 and cost `[0,1,0]`. In every case the read outputs are `[[0,0],[0,1],[0,1],[0,0]]`. With goal `"future"`, expect blocks `[0,1,2,3]`. With no columns and the original known values, expect HOLD. With the original columns and all four allow codes changed to zero, expect HOLD because the observations split a protected class.

The [model](model.md) defines these inputs. Check [the encoding](observations.md) before decoding a rank. To evaluate your own planner, use the [finite decision checks](finite-checks.md).
