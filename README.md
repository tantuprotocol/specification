# Tantu

Tantu is a protocol for preserving consistent action across agents with different knowledge.

An agent asks a publishing tool to update a page and its preview. The connection drops. Can another agent tell whether to recover a receipt, wait for the first attempt or stop because the brief changed?

[What is Tantu?](https://tantuprotocol.org/docs/2027-01-02/) · [Architecture](https://tantuprotocol.org/docs/2027-01-02/architecture/) · [Core concepts](https://tantuprotocol.org/docs/2027-01-02/concepts/) · [MCP and A2A](https://tantuprotocol.org/docs/2027-01-02/protocols/) · [Quickstart](https://tantuprotocol.org/docs/2027-01-02/handoff/)

- **Communicate** only what the receiver still needs to distinguish the correct action.
- **Remember** distinctions that could affect a future action or a required record.
- **Compute locally** from current evidence when it settles the decision. Reuse a result only while its evidence remains valid.
- **Coordinate** when another action can invalidate the promised outcome or a shared constraint.

[Action rule](https://github.com/tantuprotocol/specification/blob/main/finite.md#action-rule) · [Executable example](https://github.com/tantuprotocol/specification/blob/main/execution_checks.py)

Given this view, return the outcome shared by every remaining possibility. If they disagree, obtain an authorized distinction or hold. Keep what can still change a later outcome.

[Concurrent actions](https://github.com/tantuprotocol/specification/blob/main/finite.md#concurrent-actions) · Two workers can each see a spare copy and still remove the last one together. Check the entire group before allowing independent action. If a shared condition can change, protect it at the moment of the effect or hold.

The example discovers the smallest conflicting groups without a list of pairwise conflicts. For three live copies the whole group conflicts. If only two might be live, a pair can already conflict. The search assumes a complete finite model and distinct, once-only actions.

## Offline documentation

[Read the complete edition](docs/2027-01-02/README.md) · [Download the ZIP](docs/tantu-docs-2027-01-02.zip?raw=true) · [SHA-256](docs/tantu-docs-2027-01-02.zip.sha256) · [Manifest](docs/2027-01-02/manifest.json)

Check the ZIP digest against the release notes. Extract the directory and run `python3 -ISB verify.py` inside it with Python 3.10+ and SQLite. The guide includes all 36 chapters, the runnable handoff and the original file reader kit. The Linux isolation check is documented in the archive.

## Verify this publication

Use Python 3.10+ and Node.js 22+ in a clean checkout. Run the same checks as CI with the standard libraries.

    python3 -ISB verify.py

[Finite suite](conformance/README.md) · [Research evidence](research/README.md) · [Changes and pins](CHANGELOG.md) · [CI runs](https://github.com/tantuprotocol/specification/actions/workflows/verify.yml)

The finite suite compares 6,486 local cases across two implementations. The file reader separately checks 18,460 records. The 16 executable examples illustrate host choices. Each count has a different scope.

## Protocol versions

| Version | Specification | Identifier |
| --- | --- | --- |
| 2026-12-30 (latest) | [Finite decisions and concurrent actions](finite.md) | `tantu/2026-12-30` |
| 2026-12-29 | [Finite decisions](https://github.com/tantuprotocol/specification/blob/a472b1287ce94f467000b8e6bb3d485ba3c2ed1b/finite.md) | `tantu/2026-12-29` |
| 2026-12-28 | [File updates](specification.md) | `tantu/2026-12-28` |

Use the exact identifier for the operation. Hosts apply the file update rules when writing files. A finite decision cannot authorize a write.

[Version history](https://tantuprotocol.org/evolution/) · [Version index (JSON)](https://tantuprotocol.org/versions.json) · [White paper](https://tantuprotocol.org/whitepaper.pdf) · [Try a handoff](https://tantuprotocol.org/examples/)

## Start with a read

An editor changes a file and restores it. A publisher comparing the endpoints can skip that file. An auditor reconstructing the intervening edits still needs the history.

A host can compute the answer directly, verify an earlier result or share one completed read inside the same live batch. A changed grant or uncertain observation stops it. Independent checks still apply.

Explicitly agree on the same rules before using this optional path. Read the [local execution rules](finite.md#local-execution) and run `python3 execution_checks.py` for sixteen synthetic checks. They model the host choices, including an invalidated snapshot and two replies that differ only in their reason. The examples assume a trusted host and do not authorize any operation.

## Migrating an implementation

Use `tantu/YYYY-MM-DD` for every published protocol identifier. Reject unrecognized values. Never change the identifier on an existing record. For a new submission, reconcile any uncertain outcome, issue a new request, recompute the binding from the staged bytes and obtain a fresh approval.

## File updates and approval

An agent prepares a revised page and a new preview. A second agent receives the proposal. Assume the other checks pass.

| Current observation | Local result | Host behavior |
| --- | --- | --- |
| Access was revoked | `reject/revoked` | Do not apply the update or disclose a receipt. |
| The earlier attempt has an unknown outcome | `hold/effect` | Reconcile the earlier attempt before retrying. |
| The same change already committed | `replay/committed` | Check the candidate and disclosure rights before returning a receipt. Never write again. |
| All checks pass and the reviewed version is current | `ready/current` | Verify separate approval and protect the checks through commit. |

A proposal identifies an exact change and grants no permission. When conditions overlap, apply the [ordered decision table](specification.md#7-ordered-evaluation) from the first row.

## Implement a file update reader

[Download the offline kit](wire/tantu-wire-2026-12-28.zip?raw=true) · [SHA-256](wire/tantu-wire-2026-12-28.zip.sha256) · [Reader source](wire/reader.py)

Verify the ZIP digest, extract it and run `python3 -ISB verify.py` with Python 3.9 or later. The fixture generator prepares 18,460 records. A separate reader then checks the verdict and reason for each record. These local checks do not exercise live host effects.

1. Validate the original bytes of the [sample proposal](wire/proposal.json). The [proposal schema](wire/proposal.schema.json) covers structure. Check duplicate names and exact numbers before a lossy conversion.
2. Decode the [proposed bytes](wire/output-bytes.hex.json) and reproduce the 611-byte binding in section 10.3.
3. Run all [17 synthetic cases](examples.md). Only the proposal crosses the handoff. Obtain current evidence locally.
4. Describe the version, role, transport and failure cases you tested. A reader result alone says nothing about atomic writes or crash recovery.

## Participate

[Open a specification issue](https://github.com/tantuprotocol/specification/issues) with the section number, a synthetic input and the two interpretations you want to compare. See [how to contribute](CONTRIBUTING.md) for proposed changes and security boundaries.

## Licensing and governance

SILT LLC publishes the [specifications, code and tests](https://www.apache.org/licenses/LICENSE-2.0) under Apache-2.0 and the [white paper and guides](https://creativecommons.org/licenses/by/4.0/) under CC BY 4.0.

[License scope](https://github.com/tantuprotocol/specification/blob/main/LICENSE-SCOPE.md) · [Governance](https://github.com/tantuprotocol/specification/blob/main/GOVERNANCE.md) · [Contribute](https://github.com/tantuprotocol/specification/blob/main/CONTRIBUTING.md)
