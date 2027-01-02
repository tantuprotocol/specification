# Version history and proposals

Choose a documentation date in the menu. For an operation, use the exact protocol identifier agreed by its participants. [Version index (JSON)](manifest.json) · [Documentation index](README.md)

## 2027-01-02

**Documentation and verification**

[Get started](index.md) follows a single handoff from a lost reply to a verified outcome. This edition includes a runnable example, an architecture diagram and guidance on using Tantu with MCP and A2A.

The [finite suite](finite-checks.md) compares 6,486 cases. The [evidence index](https://github.com/tantuprotocol/specification/tree/8faf4efc03f53eedb97b6595e32132c286579b06/research) separates 33 new synthetic observations from earlier model results. The [verification release](https://github.com/tantuprotocol/specification/releases/tag/verification-20270102-8faf4ef) pins the checks. Finite decisions still use `tantu/2026-12-30` and file updates still use `tantu/2026-12-28`.

## 2026-12-30

**Finite decisions** · `tantu/2026-12-30`

The [concurrent actions rule](coordination.md) covers groups of operations that may overlap. It defines when a host can promise the same outcome in any order and what to do if that promise fails. Hosts must agree on this edition explicitly. The finite model, local read rules and file update format are unchanged.

[Action rule](model.md) · [Runnable checks](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/execution_checks.py) · [Previous text](https://github.com/tantuprotocol/specification/blob/a472b1287ce94f467000b8e6bb3d485ba3c2ed1b/finite.md)

- [Specification](resources/finite.md) · [Markdown](resources/finite.md) · [White paper](whitepaper.md) · [Source](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/finite.md)
- [Document index](README.md) · [Checksums](manifest.json)

## 2026-12-29

**Finite decisions** · `tantu/2026-12-29`

This edition introduced a finite model for choosing observations and retaining distinctions for future actions. Its same-day revision added optional local execution for pure reads. Both parties must agree on the exact model and execution rules. File updates keep their original identifier. This edition makes no claim about overlapping actions.

[Model](https://tantuprotocol.org/docs/2026-12-29/model/) · [Local execution](https://tantuprotocol.org/docs/2026-12-29/local-execution/) · [Checks](https://tantuprotocol.org/docs/2026-12-29/finite-checks/)

[Specification](https://tantuprotocol.org/versions/2026-12-29/) · [White paper](https://tantuprotocol.org/versions/2026-12-29/whitepaper.pdf) · [Source](https://github.com/tantuprotocol/specification/blob/a472b1287ce94f467000b8e6bb3d485ba3c2ed1b/finite.md)

## 2026-12-28

**File updates** · `tantu/2026-12-28`

One proposal identifies all files in an update. The receiver evaluates 17 ordered cases. The host checks authority and approval before committing.

The local test frame has exactly two keys, `proposal` and `now`. Update test adapters and fixtures together. MCP examples use `proposalBase64`. Send the nine-field proposal directly to a receiving endpoint. Its binding and the receipt format are unchanged.

- [Specification](wire/specification.md) · [Markdown](wire/specification.md) · [Previous publication](https://github.com/tantuprotocol/specification/blob/3a416f42a73182158af28f6dbf9123077d0ef0f4/specification.md)
- [Schemas and test cases](checks.md) · [Document index](wire/README.md) · [Checksums](wire/SHA256SUMS.txt)

## Upgrading a reader

Match the published identifier exactly. Reject unrecognized identifiers before looking up work state. Never translate a stored proposal in place. For example, to resubmit a file update, issue a fresh proposal with a new request identifier, compute its binding from the staged bytes and obtain fresh approval. Keep existing receipts tied to their original requests. Reconcile an uncertain outcome before submitting another write.

## How changes are recorded

Each snapshot identifies the revision, affected sections, compatibility impact and any migration steps. The latest compatible revision replaces the previous publication for the same day. A protocol change on a later day opens a new dated edition. The calendar uses UTC+08:00. An unchanged day creates no edition. Pin the exact revision for an agreement. Earlier commits remain available. A change to the binding, decision order or permitted effects needs a new identifier and migration examples. Website updates do not change the protocol version.

The specification defines the protocol. Integration guides, fixture conventions and the example storage schema describe implementation choices.

## Preserve interoperability

A reader accepts exactly the defined fields and types. It rejects unsupported versions, additional members of fixed objects and unknown operations expressed as additional fields. A local scheduling hint or an approval reference belongs outside the proposal and the two-field result.

| Proposal | File update rules | Evidence needed for a change |
| --- | --- | --- |
| Delete, move or rename | Unsupported. Null in `writes` means the target must be absent before creation. | Define source and destination preconditions, alias collisions, atomic visibility, replay and recovery. |
| Larger maps | At most 64 entries per proposal map and 256 per observation map. | Measure memory and framing costs. Preserve the intended atomic unit. |
| Comments in JSON | Comments are invalid on the wire. | Keep authoring separate. Reject duplicates and preserve exact numbers before producing strict JSON. |
| Alternate content digests | Stream bytes through SHA-256 for each file. | Specify a new binding with unambiguous algorithm identification and independent vectors. |

An incompatible interpretation needs a distinct wire identifier. Keep the old reader tests and specify the failure observed by an old peer. Never silently discard unsupported operations, truncate a map or weaken the binding to make a retry succeed.

## Propose a change

Report a difference or propose a change on [GitHub](https://github.com/tantuprotocol/specification/issues). Include the version date, section, a minimal synthetic case and the expected and actual results. Keep credentials, private source, real proposal data and personal information out of examples.

```text
Affected section
Smallest synthetic example
Current and proposed results
Old-reader behavior
Failure and recovery cases
Privacy impact
Independent reproduction
```

## Review criteria

For a clarification, show that existing conforming inputs keep their meaning. For a behavior change, supply both a passing example and a counterexample. Have a second implementation reproduce the result from the text and fixtures alone. Report disagreements and material objections alongside the proposed resolution.

[Governance](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/GOVERNANCE.md) · [How to contribute](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/CONTRIBUTING.md) · [License scope](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/LICENSE-SCOPE.md)

Community review connects each proposed change to reproducible cases. Record the feedback, the resolution and the version that incorporates the change.
