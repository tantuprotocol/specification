# File update quickstart

Verify the `tantu/2026-12-28` file binding using two JSON files and Python 3.9 or later. Then change one local observation and check the result.

## Read the proposal

Open the [proposal](wire/proposal.json). The request is `edit-1`. In `writes`, the digest for `page` identifies the old contents. The value `null` for `preview` means that the file must be absent.

## Check the proposed output

Recover the [candidate bytes](wire/output-bytes.hex.json) and follow the [binding rules](encoding.md). The digest must equal `change` in the proposal. Swapping the two files or removing the final newline from the preview changes that digest.

Compare the preview with and without its final line feed.

```python
from hashlib import sha256

preview = bytes.fromhex("507265766965772056320a")
print(len(preview))
print(sha256(preview).hexdigest())
print(sha256(preview[:-1]).digest() == sha256(preview).digest())
```

Expected output

```text
11
928532328bbefa708f9b92e3439ce10a24da3ac6f7ea851fc193c913c2adb94d
False
```

This digest covers only the preview. The [complete binding](worked-example.md) also includes the page, the starting version and the evidence in the proposal.

## Reproduce the complete change

Download [proposal.json](wire/proposal.json) and [output-bytes.hex.json](wire/output-bytes.hex.json). Save both files in the same directory. Run this example from that directory. It assumes these two known fixtures. A production reader must validate the [original bytes](readers.md) before decoding untrusted data.

```python
from hashlib import sha256
from pathlib import Path
import json

def read(name):
    return json.loads(Path(name).read_bytes())

proposal = read("proposal.json")
if proposal["spec"] != "tantu/2026-12-28":
    raise ValueError("Unsupported protocol identifier")
files = read("output-bytes.hex.json")
if files.keys() != proposal["writes"].keys():
    raise ValueError("Output aliases differ")

outputs = {
    key: sha256(bytes.fromhex(value)).hexdigest()
    for key, value in files.items()
}
base = proposal["base"]
pin = [base["revision"], base["version"], base["manifest"]]
binding = [proposal["spec"], proposal["work"], proposal["request"], pin]
for key in ("reads", "writes", "decisions", "checks"):
    binding.append(sorted(proposal[key].items()))
binding.append(sorted(outputs.items()))
data = json.dumps(binding, separators=(",", ":")).encode("utf-8")
digest = sha256(data).hexdigest()
print(len(data))
print(digest)
print(digest == proposal["change"])
```

Expected output

```text
611
f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b
True
```

Try deleting the final `0a` in the preview hex string in a local copy. The last line becomes `False` even though the binding is still 611 bytes. Restore the fixture before continuing.

If the length differs, check the [exact encoded array](worked-example.md) for spaces, key order and omitted nulls. If only the digest differs, compare the decoded output bytes and their aliases.

## Observe the destination

A real receiver reads the current state itself. This [local fixture](resources/local-only.json) models a successful lookup.

| Change to the observation | First matching result |
| --- | --- |
| Everything still matches | `ready/current` |
| Set access to denied | `reject/revoked` |
| Omit the preview entry | `hold/missing` |
| Set the prior effect to unknown | `hold/effect` |

[Open the decision controls](decisions.md). Change Current access to Revoked, then Unknown. The local verdict changes from `reject/revoked` to `hold/access`. The demo never submits a write.

## Stop before writing

Keep the proposal fixed. Suppose access is withdrawn after `ready/current`. At commit the host checks again and gets `reject/revoked`. Neither file changes. Even with current access, the host must verify separate approval for this exact update.

Try the [interactive examples](examples.md), compare [your reader](conformance.md) against all 17 outcomes or carry the proposal through [MCP or A2A](bindings.md).
