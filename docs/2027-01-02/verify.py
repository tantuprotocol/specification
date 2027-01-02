# SPDX-License-Identifier: Apache-2.0
# Copyright SILT LLC
"""Check a complete Tantu documentation edition using Python 3.10+."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
GUIDE = {"date": "2027-01-02", "tag": "docs-2027-01-02-r2", "pages": ["index", "architecture", "concepts", "protocols", "handoff", "finite-example", "model", "observations", "local-execution", "coordination", "finite-checks", "introduction", "quickstart", "specification", "schema", "encoding", "decisions", "apply", "receipts", "recovery", "late-replies", "readers", "evidence", "security", "interop", "bindings", "workflows", "examples", "worked-example", "conformance", "checks", "testing", "host-tests", "references", "whitepaper", "evolution"], "agreements": ["tantu/2026-12-30", "tantu/2026-12-28"], "items": ["LICENSE", "LICENSE-DOCS", "NOTICE", "README.md", "apply.md", "architecture.md", "bindings.md", "checks.md", "concepts.md", "conformance.md", "coordination.md", "decisions.md", "encoding.md", "evidence.md", "evolution.md", "examples.md", "finite-checks.md", "finite-example.md", "handoff.md", "handoff.py", "host-tests.md", "index.md", "interop.md", "introduction.md", "isolate.py", "late-replies.md", "local-execution.md", "manifest.json", "model.md", "observations.md", "protocols.md", "quickstart.md", "readers.md", "receipts.md", "recovery.md", "references.md", "resources/finite.md", "resources/local-only.json", "resources/outcomes.json", "resources/pairs.json", "schema.md", "security.md", "specification.md", "testing.md", "verify.py", "whitepaper.md", "wire/README.md", "wire/SHA256SUMS.txt", "wire/boundaries.json", "wire/carriers.py", "wire/check.py", "wire/decisions.json", "wire/frame.schema.json", "wire/output-bytes.hex.json", "wire/proposal.json", "wire/proposal.schema.json", "wire/receipt.example.json", "wire/receipt.schema.json", "wire/specification.md", "wire/tantu-wire-2026-12-28.zip", "wire/tantu-wire-2026-12-28.zip.sha256", "worked-example.md", "workflows.md"]}
expected = {
    (): 'A  ready/current\nA  reply lost\nB  replay/committed\nB  replay/committed\nWrites 1\n',
    ('--changed',): 'A  no commit\nB  hold/input\nWrites 0\n',
    ('--revoked',): 'A  ready/current\nA  reply lost\nB  unavailable\nWrites 1\n'
}


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), "Duplicate key")
    return dict(pairs)


def check(root=ROOT, pin=None):
    paths = list(root.rglob("*"))
    names = set(GUIDE["items"])
    require(all(not p.is_symlink() and (p.is_dir() or p.is_file()) for p in paths), "Linked or special entry")
    require({p.relative_to(root).as_posix() for p in paths if p.is_file()} == names, "Unexpected or missing files")
    require({p.relative_to(root).as_posix() for p in paths if p.is_dir()} == {"wire", "resources"}, "Unexpected directory")
    raw = (root / "manifest.json").read_bytes()
    require(not pin or sha256(raw).hexdigest() == pin, "Unexpected manifest SHA-256")
    m = json.loads(raw, object_pairs_hook=unique)
    require(set(m) == {"date", "tag", "pages", "agreements", "algorithm", "files"}, "Unknown manifest format")
    require(all(m[k] == GUIDE[k] for k in ("date", "tag", "pages", "agreements")), "Edition mismatch")
    require(m["algorithm"] == "SHA-256" and set(m["files"]) == names - {"manifest.json"}, "Invalid inventory")
    for name, digest in m["files"].items():
        require(sha256((root / name).read_bytes()).hexdigest() == digest, "Changed file " + name)
    for page in ["README"] + m["pages"]:
        text = (root / (page + ".md")).read_text(encoding="utf-8")
        require(text.startswith("# "), "Missing heading " + page)
        for dest in re.findall(r"\]\(([^ )\n]+)\)", text):
            if dest.startswith(("https://", "#")):
                continue
            require(dest.split("#")[0] in names, "Broken link " + page + " " + dest)
        require("](https://tantuprotocol.org/docs/" + m["date"] + "/" not in text, "Online chapter dependency")
    architecture = (root / "architecture.md").read_text(encoding="utf-8")
    require(architecture.count("```mermaid") == 1, "Missing or duplicate architecture diagram")
    handoff = (root / "handoff.md").read_text(encoding="utf-8")
    blocks = re.findall(r"\x60{3}(sh|text)\n(.*?)\x60{3}", handoff, re.S)
    require(len(blocks) == 2 * len(expected), "Missing worked example")
    for i, (flags, answer) in enumerate(expected.items()):
        kind, command = blocks[2 * i]
        require(kind == "sh" and shlex.split(command.replace("\\\n", "")) == ["python3", "-ISB", "handoff.py", *flags],
                "Command differs from the example")
        require(blocks[2 * i + 1] == ("text", answer), "Incorrect example output")
    return m


def compare_zip(path):
    stem = "tantu-docs-" + GUIDE["date"]
    payload = path.read_bytes()
    with ZipFile(BytesIO(payload)) as z:
        require(not z.comment and z.namelist() == [stem + "/" + n for n in sorted(GUIDE["items"])], "Wrong ZIP inventory")
        for info, name in zip(z.infolist(), sorted(GUIDE["items"])):
            local = (ROOT / name).read_bytes()
            require(not info.extra and not info.comment and info.external_attr >> 16 == 0o100644 and
                    info.file_size == len(local) and z.read(info) == local, "ZIP mismatch " + name)
    require(Path(str(path) + ".sha256").read_bytes() ==
            (sha256(payload).hexdigest() + "  " + stem + ".zip\n").encode("ascii"), "ZIP checksum mismatch")


def example():
    # Use an empty working directory to catch accidental local dependencies.
    with tempfile.TemporaryDirectory() as folder:
        for flags, answer in expected.items():
            result = subprocess.run([sys.executable, "-ISB", str(ROOT / "handoff.py"), *flags],
                                    cwd=folder, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.PIPE, check=True, timeout=30)
            require(not result.stderr and result.stdout.replace(b"\r\n", b"\n") == answer.encode(), "Wrong result " + str(flags))
            print("PASS", " ".join(flags) or "recover twice", " / ".join(answer.splitlines()))


def negatives():
    """Check damage in throwaway copies without modifying a single release file."""
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder) / "copy"
        shutil.copytree(ROOT, root)
        pin = sha256((ROOT / "manifest.json").read_bytes()).hexdigest()

        def reject(description):
            try:
                check(root, pin)
            except (SystemExit, ValueError):
                return
            raise SystemExit("Undetected " + description)

        check(root, pin)
        for name in GUIDE["items"]:
            path = root / name
            original = path.read_bytes()
            path.write_bytes(original + b"!")
            reject(name)
            path.unlink()
            reject("omitted " + name)
            path.write_bytes(original)
        (root / "extra.txt").write_bytes(b"extra")
        reject("extra entry")
        (root / "extra.txt").unlink()
        path = root / "manifest.json"
        original = path.read_bytes()
        path.write_bytes(b'{"tag":"wrong",' + original[1:])
        try:
            check(root)
        except SystemExit:
            pass
        else:
            raise SystemExit("Undetected duplicate key")
        print("PASS", len(GUIDE["items"]), "modifications and as many omissions, extra file and duplicate key rejected.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest-sha256")
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()
    manifest = check(pin=args.manifest_sha256)
    print("Verified", manifest["tag"], len(manifest["pages"]), "chapters and", len(manifest["files"]), "digests.")
    if args.archive:
        compare_zip(args.archive)
    if not args.check_only:
        example()
        negatives()
