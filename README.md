# Tantu

Tantu defines what an observer needs to decide, which distinctions must survive for later actions and when a host can avoid repeated work.

## Protocol versions

| Version | Specification | Identifier |
| --- | --- | --- |
| 2026-12-29 (latest) | [Finite decisions and local execution](finite.md) | `tantu/2026-12-29` |
| 2026-12-28 | [File updates](specification.md) | `tantu/2026-12-28` |

Use the exact identifier for the operation. Hosts apply the file update rules when writing files. A finite decision cannot authorize a write.

[Version history](https://tantuprotocol.org/evolution/) · [Version index (JSON)](https://tantuprotocol.org/versions.json) · [White paper](https://tantuprotocol.org/whitepaper.pdf) · [Try a handoff](https://tantuprotocol.org/examples/)

## Start with a read

An editor changes a file and restores it. A publisher comparing the endpoints can skip that file. An auditor reconstructing the intervening edits still needs the history.

A host can compute the answer directly, verify an earlier result or share one completed read inside the same live batch. A local read needs no ticket. A changed grant or uncertain observation stops it. Independent checks still apply.

Explicitly agree on the same rules before using this optional path. Read the [local execution rules](finite.md#local-execution) and run `python3 execution_checks.py` for six synthetic examples. They model the host choices, including an invalidated snapshot and two replies that differ only in their reason. The examples assume a trusted host and do not authorize any operation.

## Migrating an implementation

Use `tantu/YYYY-MM-DD` for every published protocol identifier. Reject unrecognized values. Never relabel a ticket, approval or receipt in place. For a new submission, reconcile any uncertain outcome, issue a new request, recompute the binding from the staged bytes and obtain a fresh approval.

## The same proposal can have different outcomes

An agent prepares a revised page and a new preview. A second agent receives the ticket. Assume the other checks pass.

| Current observation | Local result | Host behavior |
| --- | --- | --- |
| Access was revoked | `reject/revoked` | Do not apply the update or disclose a receipt. |
| The earlier attempt has an unknown outcome | `hold/effect` | Reconcile the earlier attempt before retrying. |
| The same change already committed | `replay/committed` | Check the candidate and disclosure rights before returning a receipt. Never write again. |
| All checks pass and the reviewed version is current | `ready/current` | Verify separate approval and protect the checks through commit. |

A ticket identifies a proposal. It cannot grant permission. When conditions overlap, apply the [ordered decision table](https://tantuprotocol.org/specification/#section-7) from the first row.

## Implement a file update reader

1. Validate the original bytes of the [sample ticket](https://tantuprotocol.org/wire/ticket.json). The [ticket schema](https://tantuprotocol.org/wire/ticket.schema.json) covers structure. Check duplicate names and exact numbers before a lossy conversion.
2. Decode the [proposed bytes](https://tantuprotocol.org/wire/output-bytes.hex.json) and reproduce the 611-byte binding in section 10.3.
3. Run all [17 synthetic cases](examples.md). Only the ticket crosses the handoff. Obtain current evidence locally.
4. Describe the version, role, transport and failure cases you tested. A reader result alone says nothing about atomic writes or crash recovery.

## Participate

[Open a specification issue](https://github.com/tantuprotocol/specification/issues) with the section number, a synthetic input and the two interpretations you want to compare. See [how to contribute](CONTRIBUTING.md) for proposed changes and security boundaries.

No open-source license has been selected for this repository.
