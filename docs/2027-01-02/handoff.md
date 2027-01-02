# Quickstart

Run two local agents against a temporary SQLite store. Agent A submits a page and preview, then exits before it receives confirmation. Agent B starts in a separate process with the original handoff. Its job is to finish the request without publishing twice.

## Run the example

Open a shell in this folder next to [handoff.py](handoff.py). The commands below use a POSIX shell. Use Python 3.10 or later with SQLite support. The example needs no account, external packages or network connection.

```sh
python3 -ISB handoff.py
```

```text
A  ready/current
A  reply lost
B  replay/committed
B  replay/committed
Writes 1
```

Agent A’s exit happens after the transaction commits. Agent B finds the recorded outcome and repeats the same request once more. Check the final line. Two recoveries still leave exactly one committed update.

## Change the brief

```sh
python3 -ISB \
  handoff.py --changed
```

```text
A  no commit
B  hold/input
Writes 0
```

This time Agent A stops before a write. An editor changes the brief before Agent B resumes. The staged outputs still match the proposal, but one input no longer matches. Agent B leaves both targets untouched.

## Revoke access

```sh
python3 -ISB \
  handoff.py --revoked
```

```text
A  ready/current
A  reply lost
B  unavailable
Writes 1
```

Agent A commits and loses its reply. The host withdraws Agent B’s access before recovery. Agent B sees `unavailable`. The local test harness can still count one write. The receiver learns nothing about the existence of a receipt from that response.

## Inspect the implementation

Open the script and follow `submit`, `receive` and `run`. It uses the public file reader, a fixed approval and two simulated agent identities. Each run creates a fresh workspace. It checks the stored outputs and receipt before cleaning up.

To verify your copy, compare its SHA-256 with the example digest in the [documentation index](manifest.json). The example exercises `tantu/2026-12-28`. A production host must supply real authentication, protect external facts through commit and control disclosure.

## Keep an offline copy

The [offline edition](README.md) includes this guide and the runnable example. Check the [manifest](manifest.json) and run `python3 -ISB verify.py` in the extracted folder.

## Implement a reader

Inspect the [exact bytes](quickstart.md) behind the update. Then implement a [reader](readers.md) and run the [file tests](checks.md). To see how little information an agent needs for a decision, continue to the [four-state example](finite-example.md).
