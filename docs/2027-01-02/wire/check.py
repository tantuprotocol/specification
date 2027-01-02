"""Tantu 2026-12-28 synthetic checks. Standard library only. No network or host writes."""
from pathlib import Path
from hashlib import sha256
from itertools import product
from base64 import b64decode
import json
import argparse
import subprocess
import sys

HERE = Path(__file__).resolve().parent
def load(name):
    return json.loads((HERE / name).read_bytes())

def compact(o):
    return json.dumps(o, separators=(",", ":"), allow_nan=False).encode("utf8")

def require(test, message):
    if not test:
        raise SystemExit(message)

def digest(data):
    return sha256(data).hexdigest()

def binding(t, staged):
    """Only for the known ASCII fixture. Parse untrusted proposals separately."""
    require(t["spec"] == "tantu/2026-12-28", "Unsupported protocol identifier")
    b = t["base"]
    parts = [t["spec"], t["work"], t["request"], [b["revision"], b["version"], b["manifest"]]]
    parts.extend(sorted(t[k].items()) for k in ("reads", "writes", "decisions", "checks"))
    parts.append(sorted((k, digest(v)) for k, v in staged.items()))
    return compact(parts)

def fixture():
    t = load("proposal.json")
    v = load("decisions.json")
    outputs = {k:bytes.fromhex(s) for k, s in load("output-bytes.hex.json").items()}
    require(t == v["proposal"] and set(outputs) == set(t["writes"]), "Fixture mismatch")
    receipt = load("receipt.example.json")
    hashes = {name:digest(data) for name,data in outputs.items()}
    installed = t["reads"] | hashes
    manifest = digest("".join(f"{k}={v}\n" for k,v in sorted(installed.items())).encode())
    expected = dict(work=t["work"], request=t["request"], change=t["change"],
                    prior=t["base"], outputs=hashes,
                    successor=dict(version="build-2", revision=2, manifest=manifest))
    require(receipt == expected, "Receipt fixture mismatch")
    raw = binding(t, outputs)
    require(len(raw) == 611 and digest(raw) == t["change"] == "f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b", "Bad binding")
    for altered in ({"page":outputs["preview"], "preview":outputs["page"]},
                    dict(outputs, preview=outputs["preview"][:-1])):
        require(digest(binding(t, altered)) != t["change"], "Output substitution missed")
    require([c["row"] for c in v["cases"]] == list(range(1,18)), "Incomplete decision table")
    return v

def cases(v):
    t = v["proposal"]
    for c in v["cases"]:
        yield compact({"proposal":t, "now":v["now"] | c["replace"]}), c["row"]
    # Generate overlaps by construction. The first active fault determines the row.
    bad = "a"*64
    for flags in product(*(range(n) for n in (2,2,3,4,3,2,2,2,2,2,2,2))):
        invalid,scope,access,effect,candidate,cov,missing,target,source,decision,check,pin = flags
        n = v["now"].copy()
        if invalid: n["extension"] = True
        if scope: n["work"] = "other"
        n["access"] = ["granted","denied","unknown"][access]
        n["effect"] = ["none","unknown","committed","committed"][effect]
        n["record"] = [None,None,t["change"],bad][effect]
        n["candidate"] = [t["change"],None,bad][candidate]
        if cov: n["coverage"] = "unknown"
        n["assets"] = n["assets"].copy()
        if missing: del n["assets"]["preview"]
        if target: n["assets"]["page"] = bad
        if source: n["assets"]["brief"] = bad
        if decision: n["decisions"] = {"policy":bad}
        if check: n["checks"] = {"editorial":bad}
        if pin: n["head"] = n["head"] | {"revision":2}
        active = (invalid,scope,access==1,access==2,effect==1,effect==2,effect==3,
                  candidate==1,candidate==2,cov,missing,target,source,decision,check,pin,True)
        yield compact({"proposal":t,"now":n}), next(i for i,a in enumerate(active,1) if a)
    baseline = compact({"proposal":t,"now":v["now"]})
    for c in load("boundaries.json"):
        data = baseline
        if "replace" in c:
            old,new = c["replace"]
            require(old.encode() in data,"Bad mutation")
            data = data.replace(old.encode(),new.encode(),1)
        if "pad" in c: data = data.ljust(c["pad"])
        if "raw" in c: data = b64decode(c["raw"],validate=True)
        data = bytes.fromhex(c.get("prefix","")) + data + bytes.fromhex(c.get("suffix",""))
        require(b"\n" not in data,"Embedded delimiter")
        yield data,c["row"]

def unique(pairs):
    require(len(pairs)==len(dict(pairs)), "Duplicate output key")
    return dict(pairs)

def compare(data, rows, v):
    lines=data.removesuffix(b"\n").split(b"\n")
    require(len(lines)==len(rows),f"Expected {len(rows)} lines, got {len(lines)}")
    for i,(raw,row) in enumerate(zip(lines,rows),1):
        try: actual=json.loads(raw.decode("utf8"),object_pairs_hook=unique)
        except (ValueError,RecursionError): raise SystemExit(f"Invalid response at line {i}")
        require(actual == v["cases"][row-1]["expected"], f"Mismatch at line {i}, row {row}")

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit",action="store_true",help="Print only the input byte stream")
    parser.add_argument("--answers",action="store_true",help="Print only expected output records")
    parser.add_argument("--compare",type=Path,help="Compare an existing output file")
    parser.add_argument("reader",nargs=argparse.REMAINDER,help="-- TRUSTED_PROGRAM [ARGS ...]")
    arg=parser.parse_args()
    cmd=arg.reader[1:] if arg.reader[:1]==["--"] else arg.reader
    require(sum(map(bool,[arg.emit,arg.answers,arg.compare,cmd]))<=1 and (cmd or not arg.reader),"Choose one operation")
    v=fixture()
    stream=bytearray()
    rows=[]
    for line,row in cases(v):
        if rows: stream.extend(b"\n")
        stream.extend(line)
        rows.append(row)
    require(len(rows)==18460 and set(rows)==set(range(1,18)), "Incomplete cases")
    if arg.emit: sys.stdout.buffer.write(stream)
    elif arg.answers:
        for row in rows: sys.stdout.buffer.write(compact(v["cases"][row-1]["expected"])+b"\n")
    elif cmd or arg.compare:
        try:
            data=arg.compare.read_bytes() if arg.compare else subprocess.run(
                cmd,input=stream,stdout=subprocess.PIPE,timeout=120,check=True).stdout
        except (OSError,subprocess.SubprocessError) as e: raise SystemExit(str(e))
        compare(data,rows,v)
        print("Reader stream: 18460/18460 matched. Host effects untested.")
    else:
        print("Binding: 611 bytes. Two altered proposals detected.")
        print("18460 input records prepared. Reader and host untested.")

if __name__ == "__main__":
    main()
