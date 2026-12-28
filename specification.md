# Tantu 0.1

**Verifying a Proposed File Update after a Work Handoff**

Editor’s draft · [Web edition](https://tantuprotocol.org/specification/)

## Abstract

An agent finishes an edit and another agent takes over. The files still match, but an approval may have expired, the evidence for a check may have changed, or the update may already have taken effect. Tantu 0.1 describes a transport-independent ticket for a bounded file update. The receiver evaluates the ticket against observations it obtains independently. This document defines the input bytes, the binding to the proposed contents, an ordered decision procedure and the conditions for applying a change. A worked example includes the complete ticket and the exact input to its digest. A ticket carries no authority.

## 1. Scope and roles

A producer proposes creation or replacement of a finite set of files in one work scope. A receiver checks the proposal. An applying host controls the operation that changes those files. One implementation may serve several roles. A handoff may cross agents, sessions or devices. No model or agent is required.

For example, a producer prepares a revised page and a new preview. The recipient can still read the project, but someone has withdrawn permission to edit it. The recipient can identify the exact update without applying it. If an earlier attempt was committed and its reply was lost, an authorized recipient can recover the historical outcome without repeating the update.

The parties agree separately on authentication, a work namespace, the meanings of aliases and evidence, the trusted sources of candidate bytes and the consistency boundary of the store. Tantu defines no login, credentials, key exchange, service discovery, assignment, delivery, automatic approval, deletion, payment, or transaction spanning independent stores. It cannot discover all dependencies or infer a person's intent.

The terms "must", "should" and "may" denote a requirement, a recommendation and an option, respectively, for the specified role in this version. A deployment can impose stricter conditions on whether it acts. It preserves the specified evaluator result when reporting a Tantu decision.

## 2. What crosses the handoff

The only exchange object is a ticket. The receiver obtains the proposed output bytes separately and verifies their binding to the ticket. It chooses its own authenticated principal, authorized work scope, current state, rule inventory, sources of evidence, and record of prior effects.

For local testing an evaluator takes an object containing exactly two members, "ticket" and "now". The first holds the ticket. The second holds the receiver's observations. A receiving endpoint expecting a ticket must reject this outer frame. It must never accept a sender's "now", a model's assertion or a prior dialog as its current observation.

A malformed ticket yields reject/invalid before any state-dependent lookup. For a well-formed ticket the receiver resolves identifiers only in a trusted namespace. If it cannot establish a necessary fact, it represents that uncertainty as specified in Section 6 or withholds the operation when the facts cannot be represented.

## 3. Encoding and types

### 3.1. Original octets

Decode one UTF-8 JSON text as in [RFC8259]. Reject a byte order mark, an ill-formed encoding, a malformed JSON value, extra non-whitespace data or a duplicate decoded member name in any object. For example, "work" and "w\u006frk" are the same member name. A decoder that overwrites duplicate keys without exposing them cannot validate the original input. Check before converting to a native map.

All stated members are required. Reject additional members in fixed objects, unsupported versions and values of the wrong type. No strings, booleans or nulls are converted to numbers. Interpret a number using its exact mathematical value before checking the integer range. For a revision, 0.1e1 is valid and denotes 1. The value 1.00000000000000001 is invalid even on a host where floating-point conversion rounds it to 1.

To bound the work of checking a very long exponent, compare decimal digit counts before expanding a power of ten. A nonzero significand and the available number of trailing zeroes bound the possible scale of any valid revision. Floating-point approximation is unnecessary.

Ignore leading zeroes when measuring the magnitude of an exponent. The length of a significand or exponent alone does not determine whether a revision is valid.

### 3.2. Line transport

When using a stream of line records, split on LF (0x0A) alone. The stream adapter consumes the LF. A single-record line API receives the bytes of exactly one record without an LF, and rejects an LF anywhere in those bytes, even as trailing JSON whitespace. In contrast, the stream adapter reads a trailing LF as the end of that record. A final nonempty record at end of input is valid without LF. A terminating LF does not introduce a further empty record. A blank line does represent an invalid record.

Exclude the LF and at most one immediately trailing CR (0x0D) from a record's length. This same CR rule applies at end of input. Reject records longer than 131072 octets after that exclusion. Perform the CR exclusion only once. An adapter passing a record to the single-record line API preserves any trailing CR for that API. Thus, if a valid record padded with spaces occupies exactly 131072 octets, appending one CR is permitted and appending two is not. Other CR octets count toward the limit. They are JSON whitespace outside strings. An unescaped control character inside a string is invalid.

The line length limit covers the entire line record, including both members of a local test frame. It does not impose a limit on other transports. Never truncate a map to make a record fit.

On an empty, malformed or overlong record, return one reject/invalid result for that record. Discard only the remainder of the offending record, including its terminating LF if present. If that LF was already consumed, resume immediately. A reader can do this while buffering at most the limit plus a possible final CR. Producers should emit compact records followed by LF. Multi-line examples below display one JSON value each. Remove display whitespace before sending a line.

### 3.3. Identifiers, digests and pins

**Identifier**  
A case-sensitive string of 1 to 96 ASCII characters. The first is a letter or digit. The rest are letters, digits, period, underscore or hyphen. This also applies to the keys of all alias maps. Compare decoded strings exactly, without case folding or locale transformations.

**Digest**  
A string of 64 lowercase hexadecimal characters. Compute SHA-256 as specified in [RFC6234] on the indicated octets. Encode every octet of the result with its high nibble first, using the alphabet 0123456789abcdef. Preserve leading zeroes.

**Pin**  
An object containing exactly "revision", "version" and "manifest". The revision is an integer in the inclusive range 1 to 2147483647. The version is an identifier. The manifest is a digest. The work scope defines the manifest bytes. Equality requires all three values to be equal.

**Map**  
A JSON object from distinct alias identifiers to digests. Only where explicitly stated can a value be null. A missing member and an explicit null have different meanings. Map ordering in the input is insignificant.

Both ends must use the same alias definitions and evidence encoding. The host must refuse unresolved aliases, distinct asset aliases resolving to the same asset, and any attempt to turn a supplied identifier into an uncontrolled path. A label is scoped to its map. Resolve assets in the same namespace for both input and target checks.

## 4. Ticket

The ticket is an object with exactly nine members.

**spec**  
The literal string "tantu/0.1".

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
Digest of the binding in Section 5.

Digest file contents as exact octets, with no text normalization. For a decision, the shared record definition needs to distinguish changes in applicability and effect. A check record must bind the relevant rule, evidence, context and output to the extent required by the application. An installation relying on a changed environment to invalidate a check needs to bind that environment to the evidence or mark the old evidence invalid independently.

## 5. Binding the proposed contents

The producer and receiver use the same calculation. The receiver must obtain the exact output bytes it intends to apply. A claimed output digest is insufficient.

The host sets now.candidate when constructing the observation. A local evaluator uses the supplied value and does not require staged files. If the staged output aliases differ from the keys of writes, or any output bytes are unavailable, the host has no complete candidate. Set now.candidate to null. Never hash a subset or a superset, even if the resulting digest would match the ticket. Apply Section 7 in order. A local replay result cannot authorize disclosure without the complete matching outputs.

1. Construct a temporary map called outputs by digesting the bytes of each proposed file. The key set must equal that of writes. Missing or additional targets cannot be silently ignored. This map is not a ticket member.
2. For each map, pairs(map) is an array of two-element arrays. The first element is a key and the second is its value, including any null. Sort pairs by increasing ASCII key bytes, shorter prefix first. An empty map yields [].
3. Form the following array, substituting the actual values. Take the revision, version and manifest from base, even if the current head differs.

```text
[spec, work, request, [revision, version, manifest],
 pairs(reads), pairs(writes), pairs(decisions), pairs(checks),
 pairs(outputs)]
```

Serialize this array as UTF-8 JSON with no whitespace between tokens, no string escapes, and no trailing newline. All strings in this array use an alphabet that can be written without escapes. Serialize the revision in ordinary decimal integer notation without a sign, leading zeroes, fraction or exponent. Hash the resulting octets once to get change.

Neither change itself nor the host's approval enters this array. The request identifier does enter it. A second request for the same file bytes therefore has a distinct binding input. The original JSON spelling, property order, and transport delimiter do not enter the binding.

## 6. Receiver observations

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
The receiver's recomputed binding digest for the staged bytes, or null when a candidate is unavailable. Do not copy the ticket's change value into this field as evidence.

**assets**  
Map of 0 to 256 current file digests, allowing null for confirmed absence. Omit aliases whose state is unknown.

**decisions**  
Map of 0 to 256 applicable current decision digests. Omit unavailable or invalid records.

**checks**  
Map of 0 to 256 current passing evidence digests. Omit missing, failed or invalid checks.

Coverage concerns the inventory of facts that the operation needs. Check for additional relevant rules, new dependencies, unpublished changes and incomplete views. Use "unknown" if the inventory cannot be established or the ticket omits any required dependency or applicable restriction. In particular, a new applicable rule absent from the ticket forces "unknown" even if it appears in now.decisions. Checking every alias supplied by the sender cannot establish this property. Do not act contrary to any applicable restriction. An unrelated extra entry alone does not invalidate a ticket.

Distinguish an unknown inventory from a known requirement whose value is missing. For example, an unavailable page of applicable rules prevents establishing coverage. If the inventory is complete but the result of a named check is unavailable, its alias is omitted from now.checks. If both facts hold, the earlier matching row below wins.

The host determines applicability before constructing now. The evaluator uses the supplied coverage value. It must not infer applicability from an extra key alone.

## 7. Ordered evaluation

Return a JSON object containing exactly two strings named "verdict" and "reason". Test the rows in increasing numerical order and return the first match. The row numbers aid discussion only. All comparisons are exact. Evaluation never writes a file, grants approval or releases a receipt.

| # | Condition | verdict | reason |
| --- | --- | --- | --- |
| 1 | Invalid input or structure | reject | invalid |
| 2 | Work identifiers differ | reject | scope |
| 3 | Access denied | reject | revoked |
| 4 | Access unknown | hold | access |
| 5 | Prior effect unknown | hold | effect |
| 6 | Committed, record equals change | replay | committed |
| 7 | Committed, record differs | reject | request_reused |
| 8 | Candidate is null | hold | candidate |
| 9 | Candidate differs from change | reject | changed |
| 10 | Coverage unknown | hold | coverage |
| 11 | A required alias is missing | hold | missing |
| 12 | A target precondition differs | hold | target |
| 13 | Another input differs | hold | input |
| 14 | A decision differs | hold | decision |
| 15 | A check differs | hold | evidence |
| 16 | Head differs from base | recheck | head |
| 17 | Otherwise | ready | current |

Row 1 covers original bytes, all fixed members, cardinality, types, version, duplicate names, disjoint input and target keys and the effect/record relationship. A structure rejected here cannot be rescued by an apparent prior success.

Row 1 applies to both the ticket and the supplied observation. For example, 257 entries in any one of now.assets, now.decisions or now.checks yield reject/invalid even if the operation was previously committed. Return this result for malformed input. Do not turn it into a host exception.

For row 11 require every key of ticket.writes and ticket.reads in now.assets, every key of ticket.decisions in now.decisions and every key of ticket.checks in now.checks. A present null counts as present. For rows 12 through 15 compare the values at these same keys in the respective maps. A null and a digest differ. Row 16 compares all pin components.

The shorthand ready/current means the following result.

```json
{"verdict":"ready","reason":"current"}
```

For example, if a target differs and an independent check is missing, return hold/missing. For an authorized, structurally valid retry with a matching prior record but no candidate, return replay/committed locally. The host still withholds both the existence of the match and the receipt under Section 8.3. If access is denied, row 3 takes priority over that historical match.

## 8. Applying and resuming an operation

### 8.1. Work in parallel, serialize effects

For operations sharing a work state, only preparation and verification can proceed in parallel. Workers can produce candidate files in isolation and check evidence. Each result remains provisional. The applying host must serialize publication against that state, including conflicting retries. Select one candidate per operation for final evaluation. A worker's earlier success cannot reserve a right to write.

Preserve a binding between each pending operation and its authenticated association across interruption and restart. Correlate a delayed reply by work, request and change within that association. If the mapping is lost and cannot be reconstructed from trusted records, leave the response unresolved. Never select the active tab, latest request or matching output bytes as a substitute.

### 8.2. Commit boundary

1. Independently select the receiving scope and authenticated actor. Enter a consistency boundary protecting every fact that can affect this application, the staged bytes and the durable operation record.
2. Read current state and durable effects for the scoped request. Recompute the candidate from the exact bytes to be installed. Rebuild the observation and repeat Section 7 inside the boundary. If the prior effect is uncertain, stop and reconcile. Handle a history match as in Section 8.3.
3. Proceed only for ready/current and a live independent approval covering this actor, scope, operation and exact output binding. Verify the current right to act and the approval separately. Withhold on missing approval, an unresolved conflict or an unavailable check. Do not turn a host refusal into a new evaluator result.
4. Keep these conditions valid through the effect. Commit all targets, the successor pin and the durable receipt together. Enforce uniqueness of the operation by work and request. The record includes work, request, change, prior and successor pins, and the digest of each installed output. Its storage format is local.
5. Read back the durable outcome. Check the installed contents at the committed version and the matching record. If confirmation is lost or inconsistent, withhold automatic retry and resolve the prior effect from the authoritative store. A subsequent legitimate edit can have superseded the committed version.

A single transactional store is one possible implementation. A lock on a target file does not protect a separate authorization service. If a relevant external fact can change unnoticed before commit, the host cannot claim this boundary. Withhold automatic application and reconcile separately. Partial installation followed by a best-effort repair does not provide this atomic effect.

An uninterrupted sequence of notifications does not establish that the latest change arrived. If current access cannot be established, set access to unknown. If access was established at observation but cannot be protected through the write, withhold the write. A missing approval also prevents the write. An approval must cover the full Section 5 binding, including the base and dependencies. Approving only the output bytes is insufficient. Neither condition changes a previously computed local result.

### 8.3. Retries and disclosure

The pair replay/committed is a local historical observation. The evaluator can reach it before inspecting candidate availability or coverage because no new write is allowed on this path. A matching record never grants permission to apply the proposal again.

Before disclosing either the existence of a match or the receipt, the host must recheck current authorization and permission to see that record. It must validate the submitted ticket, recompute the binding from the complete submitted outputs, and verify that the ticket, candidate and stored change agree for this scoped request. If bytes are unavailable or differ, the record is inconsistent, or permission is absent or unknown, disclose neither the match nor the receipt. Never expose the raw local verdict as a history lookup service.

On a retry, access still concerns the proposed file operation. Permission to view a record alone does not satisfy that check. Maintain both authorizations through release to the specific recipient. Never redirect a delayed reply to a different association. Evaluate a fresh submission under its own association. The operation key remains the same across actors, sessions and restarts.

Where an outward error could reveal protected history, use an indistinguishable response. Tantu specifies no external error envelope. An authorized replay returns the recorded outcome for the earlier version, even if the current head has since changed. It says nothing about whether those bytes remain current.

Compare two otherwise identical requests that cannot be told whether a record exists. A hidden match and an absent record must produce equivalent outward errors. Compare the status, body and response metadata, including any headers. Ignore only variations independent of history, such as a fresh random request identifier. Do not expose a match through a field, a redirect or a cache validator. This comparison does not establish resistance to timing analysis.

A different change under an already committed work and request pair is conflicting reuse. Reject it. If records are discarded without a way to rule out a prior effect, retain uncertainty. Neither a missing reply nor an empty cache establishes that nothing happened.

A negative lookup cannot rule out a pending attempt that can still commit outside the same uniqueness check. Never allocate a fresh request to bypass an unresolved outcome.

### 8.4. Changed work state

For recheck/head, keep the candidate available while reviewing dependencies at the new head. Even if its bytes are reusable, a proposal against that new pin needs a new request identifier, a recomputed change and an approval for the new operation. Do not transplant approval or silently replace base. A hold requires resolution of the missing or changed facts before reconsideration. A reject prevents application of the rejected attempt.

## 9. Limits of observation

Consider two deployments with identical tickets, matching files and the same observed evidence. In the second, a newly applicable restriction was dropped before the evidence feed reached any observer. An evaluator given identical inputs returns identical results. Agreement among replicas of the feed cannot establish that it contains every applicable rule.

An independently operated log can establish which events it recorded. It cannot, merely by its own contents, prove that every source submitted every relevant event. Even several services can inherit the same omission. Coverage needs an independent basis for which sources, scopes and rules apply, how updates enter the inventory and which state was observed. Examples include a bounded authoritative inventory and checks that every page belongs to the same generation. These are host controls, not ticket fields.

When this basis is absent, set coverage to "unknown". If the host can neither confirm nor rule out a prior commit for this scoped request, set effect to "unknown" independently of coverage. A trace of proposed actions cannot establish what a store actually committed. A receipt proves no fact outside the boundary that recorded the effect.

## 10. Reproducible example

### 10.1. Input and output bytes

This example uses work "docs", request "edit-1", revision 1 and version "build-1". Let H(s) mean the lowercase hexadecimal SHA-256 digest of the exact UTF-8 bytes of s. Quotation marks below delimit strings and do not enter the input. LF is one octet 0x0A. Concatenation is denoted by +. No other file has a line ending in this example.

```text
prior brief         "Test project"
prior page          "Version 1"
prior preview       confirmed absent
decision policy     "rule v1"
check editorial     "style v1 pass"
output page         "Version 2"
output preview      "Preview V2" + LF
```

The short evidence records are opaque fixture strings. They exercise encoding alone. In this example the manifest digest input is the concatenation below, using the ASCII hexadecimal text returned by H. This particular manifest construction is only a fixture convention.

```text
"brief=" + H("Test project") + LF + "page=" + H("Version 1") + LF
```

### 10.2. Complete ticket

The ticket below is sufficient to reproduce the binding using the two output byte strings above. The preview is deliberately listed before the page in writes.

```json
{
 "spec": "tantu/0.1",
 "work": "docs",
 "request": "edit-1",
 "base": {
  "revision": 1,
  "version": "build-1",
  "manifest":
"26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369"
 },
 "reads": {
  "brief":
"fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030"
 },
 "writes": {
  "preview": null,
  "page":
"543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b"
 },
 "decisions": {
  "policy":
"e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
 },
 "checks": {
  "editorial":
"2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
 },
 "change":
"6099e420f6f7f9a471f51f73433d0eeeb90eb0fc715b0ddb44ca5d04cc98d031"
}
```

### 10.3. Exact binding input

Remove display space, tabs, CR and LF from the following array. None occurs inside a string in this array. This gives exactly 604 octets, without a trailing LF. In particular, page sorts before preview in both target maps.

```json
["tantu/0.1","docs","edit-1",[1,"build-1",
"26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369"
],
[["brief",
"fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030"
]],
[["page",
"543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b"
],["preview",null]],
[["policy",
"e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
]],
[["editorial",
"2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
]],
[["page",
"d77d967596b5ca3588ce4945f9bc99872303102e4bd8eebe96bd3341dd166f35"
],["preview",
"928532328bbefa708f9b92e3439ce10a24da3ac6f7ea851fc193c913c2adb94d"
]]]
```

The resulting change digest is the following single string shown without quotation marks.

```text
6099e420f6f7f9a471f51f73433d0eeeb90eb0fc715b0ddb44ca5d04cc98d031
```

### 10.4. Local test observation

Use the following object as now and the ticket above as ticket in the local frame. The observation assumes an authorized editor, a complete inventory and no earlier effect. The candidate is computed from the two output files.

```json
{
 "work": "docs",
 "head": {
  "revision": 1,
  "version": "build-1",
  "manifest":
"26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369"
 },
 "access": "granted",
 "coverage": "complete",
 "effect": "none",
 "record": null,
 "candidate":
"6099e420f6f7f9a471f51f73433d0eeeb90eb0fc715b0ddb44ca5d04cc98d031",
 "assets": {
  "page":
"543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b",
  "brief":
"fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030",
  "preview": null
 },
 "decisions": {
  "policy":
"e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
 },
 "checks": {
  "editorial":
"2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
 }
}
```

The result is ready/current. With only the value of now.decisions.policy replaced by H("rule v2"), the result is hold/decision. If instead a newly applicable restriction is missing from the original ticket, set now.coverage to "unknown" and obtain hold/coverage. Restore the original observation before each comparison.

## 11. Conformance, comparisons and versioning

A producer demonstrates exact outputs for the binding example, including the octet count and digest. A reader demonstrates raw-input validation and both output strings for every decision row. Test pairs of matching conditions to expose precedence errors. Include an escaped duplicate key, a rounded fraction, a final CR, a CR inside the record, an EOF-terminated record and recovery after an overlong record.

An applying receiver additionally demonstrates a changed grant, unavailable evidence, approval for a different output, concurrent retries, loss of a reply, recovery after restart, rollback on failure between targets, and a fault before receipt storage. A separate observer checks persisted bytes, the successor pin, receipt and the count of actual effects. For a valid retry the total remains one committed operation, even when it updated multiple targets.

Demonstrate current access despite incomplete notifications, valid permission at receipt release, and recovery from lost history without a duplicate effect. Observe outcomes independently. Report whether unrelated operations can still complete.

For comparison, a receiver that rejects everything avoids unintended writes but fails the unchanged positive case. Checking the target alone misses a changed decision. Checking only a project pin cannot reveal an external revocation. Include a baseline with transactional preconditions and an independent policy source. If it meets the same requirements, the comparison establishes no extra safety from the ticket alone. Report unintended writes, unnecessary holds, duplicate effects and unresolved observations separately.

Identify the roles, inputs, boundaries, transport and versions covered by a claim. Local evaluation does not demonstrate transport compatibility. A second language in one repository does not establish independent deployment. An interoperability claim needs actual exchange and observation of outcomes across the implementations it names.

Only the specified version is recognized. Reject any other spec value. Changes to binding, decision order or permissible effects require a distinct version identifier and migration examples. Never silently reinterpret an old ticket or downgrade an unsupported one. Existing transports may carry the ticket if they preserve the validated semantics. A relay that discards duplicate keys or exact numbers before any original-byte validation cannot establish reader conformance.

## 12. Relationship to other work

The agent dialog requirements in [USECASES] address resumption, cross-hop correlation and action-specific approval. [HANDOFF] describes offers, status replies and handling of uncertain outcomes. A valid dialog or signed status can help identify the intended operation. The applying host still needs the current dependencies of the proposed bytes.

[CHECKPOINT] already describes reconciling earlier effects and rechecking approvals. [FENCING] considers invalidation of dependent results at release time. This document specifies one bounded binding and decision procedure for file updates. It does not require a particular checkpoint or dialog protocol. The cited Internet-Drafts remain works in progress.

## 13. Privacy Considerations

Even a content-free alias may link a user across services. A digest of a predictable document or decision can reveal its contents through guessing. Keep credentials, personal history and unnecessary context out of tickets. Prefer short-lived, scoped aliases and protect both the transfer and any stored copies. Expire access separately from retaining the minimum record needed to reconcile retries.

A reason such as revoked, decision or committed can reveal the existence of a person, policy or earlier action. Keep detailed outcomes inside the authorized boundary. Limit external responses and diagnostics accordingly.

## 14. Security Considerations

A digest binds content. It neither authenticates the producer nor proves the truth or freshness of evidence. Require authenticated associations, integrity protection, and trusted resolution of staged bytes. Reject ambiguous mappings and prevent target substitution between resolution and use. Treat all inputs as data, including strings that resemble object properties or filesystem names.

Bound decoder work, including nesting and numeric conversion. A parser must preserve required distinctions among missing, null, false and zero. A schema applied after lossy parsing cannot detect overwritten fields or rounded numbers.

The If-Match precondition in Section 13.1.1 of [RFC9110] can guard a selected representation. A validator for a file alone does not necessarily cover a separate policy. Repeating a read before a write still leaves a race when the two are uncoordinated. Do not claim atomic behavior for a store that can commit the files and lose the record, or for an external grant outside its protection.

Use the fail-closed treatment in Section 8.3 for an uncertain retry. Protect the operation store against rollback and reassignment of old identifiers. A restored backup can predate the effect under investigation.

## 15. IANA Considerations

This document has no IANA actions.

## 16. Normative References

**[RFC6234]**  
Eastlake 3rd, D. and T. Hansen, "US Secure Hash Algorithms (SHA and SHA-based HMAC and HKDF)", RFC 6234, DOI 10.17487/RFC6234, May 2011, <https://www.rfc-editor.org/rfc/rfc6234>.

**[RFC8259]**  
Bray, T., Ed., "The JavaScript Object Notation (JSON) Data Interchange Format", STD 90, RFC 8259, DOI 10.17487/RFC8259, December 2017, <https://www.rfc-editor.org/rfc/rfc8259>.

## 17. Informative References

**[CHECKPOINT]**  
OpenCheckpoint, "OpenCheckpoint Specification v0.1", Draft accessed 28 December 2026, <https://opencheckpoint.org/specification/>.

**[FENCING]**  
Das, S. K., "Dependency Invalidation and Generation Fencing for AI-Derived Artifacts", Work in Progress, Internet-Draft, draft-das-ai-artifact-invalidation-fencing-00, 1 December 2026, <https://datatracker.ietf.org/doc/html/draft-das-ai-artifact-invalidation-fencing-00>.

**[HANDOFF]**  
Srivastava, K., "Signed Handoff Context for Agentic Dialogs", Work in Progress, Internet-Draft, draft-srivastava-agentproto-handoff-context-02, 15 November 2026, <https://datatracker.ietf.org/doc/html/draft-srivastava-agentproto-handoff-context-02>.

**[RFC9110]**  
Fielding, R., Ed., Nottingham, M., Ed., and J. Reschke, Ed., "HTTP Semantics", RFC 9110, DOI 10.17487/RFC9110, June 2022, <https://www.rfc-editor.org/rfc/rfc9110>.

**[USECASES]**  
Reddy, T., Sarker, Z., and K. Yao, "Agentic AI Use Cases and Requirements", Work in Progress, Internet-Draft, draft-ietf-agentproto-usecases-requirements-01, 9 December 2026, <https://datatracker.ietf.org/doc/html/draft-ietf-agentproto-usecases-requirements-01>.

## Author

Ailin Sun Bindu
