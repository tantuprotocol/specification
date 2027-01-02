# Proposals and observations

## What crosses the handoff

A proposal identifies one exact file update and the conditions it depends on. It is the only object exchanged by this protocol. The receiver obtains the proposed output bytes separately and verifies their binding to the proposal. It chooses its own authenticated principal, authorized work scope, current state, rule inventory, sources of evidence, and record of prior effects.

For local testing an evaluator takes an object containing exactly two members, "proposal" and "now". The first holds the proposal. The second holds the receiver's observations. A receiving endpoint expecting a proposal must reject this outer frame. It must never accept a sender's "now", a model's assertion or a prior dialog as its current observation.

A malformed proposal yields reject/invalid before any state-dependent lookup. For a well-formed proposal the receiver resolves identifiers only in a trusted namespace. If it cannot establish a necessary fact, it represents that uncertainty as specified in [Receiver observations](schema.md) or withholds the operation when the facts cannot be represented.

## Proposal

A proposal has exactly nine members.

**spec**  
The literal string "tantu/2026-12-28".

**work**  
Identifier for the agreed work scope.

**request**  
Identifier unique within work to this operation. Reuse the same value for retries of this operation only.

**base**  
Pin of the reviewed state on which the proposal relies.

**reads**  
Map of 0 to 64 other inputs to their content digests.

**writes**  
Map of 1 to 64 targets to their prior content digests, or null for a target whose absence was confirmed. Null requests creation conditional on continued absence. The keys of reads and writes must be disjoint. A modified target's prior value is already covered here.

**decisions**  
Map of 1 to 64 applicable decisions to the digests of the decision records.

**checks**  
Map of 1 to 64 successful checks to the digests of their evidence records.

**change**  
Digest of the binding in [Binding the proposed contents](encoding.md).

Digest file contents as exact octets, with no text normalization. For a decision, the shared record definition needs to distinguish changes in applicability and effect. A check record must bind the relevant rule, evidence, context and output to the extent required by the application. An installation relying on a changed environment to invalidate a check needs to bind that environment to the evidence or mark the old evidence invalid independently.

## Receiver observations

The local object now has exactly ten members. A missing member is a structural error even where null is permitted.

**work**  
Identifier of the actual receiving scope.

**head**  
The current pin in that scope.

**access**  
One of "granted", "denied" or "unknown" for the authenticated principal, scope and requested operation. Reflect expiration and revocation.

**coverage**  
Either "complete" or "unknown". The host establishes coverage independently as described below.

**effect**  
One of "none", "unknown" or "committed" for the scoped request. A cache miss cannot establish "none".

**record**  
The prior change digest when effect is "committed". It must be null in both other cases.

**candidate**  
The receiver's recomputed binding digest for the staged bytes, or null when a candidate is unavailable. Do not copy the proposal's change value into this field as evidence.

**assets**  
Map of 0 to 256 current file digests, allowing null for confirmed absence. Omit aliases whose state is unknown.

**decisions**  
Map of 0 to 256 applicable current decision digests. Omit unavailable or invalid records.

**checks**  
Map of 0 to 256 current passing evidence digests. Omit missing, failed or invalid checks.

Coverage concerns the inventory of facts that the operation needs. Check for additional relevant rules, new dependencies, unpublished changes and incomplete views. Use "unknown" if the inventory cannot be established or the proposal omits any required dependency or applicable restriction. In particular, a new applicable rule absent from the proposal forces "unknown" even if it appears in now.decisions. Checking every alias supplied by the sender cannot establish this property. Do not act contrary to any applicable restriction. An unrelated extra entry alone does not invalidate a proposal.

Distinguish an unknown inventory from a known requirement whose value is missing. For example, an unavailable page of applicable rules prevents establishing coverage. If the inventory is complete but the result of a named check is unavailable, its alias is omitted from now.checks. If both facts hold, [the earlier matching row](decisions.md) wins.

The host determines applicability before constructing now. The evaluator uses the supplied coverage value. It must not infer applicability from an extra key alone.

## Absent, unknown or invalid

Suppose the proposal requires that `preview` be absent. Change only the receiver’s observation in the [worked example](worked-example.md).

| Observation | Meaning and result |
| --- | --- |
| `assets.preview` is null | The receiver confirmed absence. The precondition matches. |
| `preview` is missing from `assets` | The receiver cannot establish the state. The result is `hold/missing`. |
| `assets.preview` contains a digest | The file already exists. The result is `hold/target`. |
| The entire `assets` member is missing | The observation is malformed. The result is `reject/invalid`. |

## Machine-readable schemas

- [Proposal schema](wire/proposal.schema.json) for the object exchanged between agents
- [Frame schema](wire/frame.schema.json) for local evaluation and tests
- Compare an [example proposal](wire/proposal.json) with the [local observation](resources/local-only.json).

Validate raw input before checking the schema. The [encoding rules](encoding.md) cover duplicate keys, number precision and record boundaries.
