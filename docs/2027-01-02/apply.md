# Commit and retry rules

## Parallel preparation and serial commits

For operations sharing a work state, only preparation and verification can proceed in parallel. Workers can produce candidate files in isolation and check evidence. Each result remains provisional. The applying host must serialize publication against that state, including conflicting retries. Select one candidate per operation for final evaluation. A worker's earlier success cannot reserve a right to write.

Preserve a binding between each pending operation and its authenticated association across interruption and restart. Correlate a delayed reply by work, request and change within that association. If the mapping is lost and cannot be reconstructed from trusted records, leave the response unresolved. Never select the active tab, latest request or matching output bytes as a substitute.

## Commit boundary

1. Independently select the receiving scope and authenticated actor. Enter a consistency boundary protecting every fact that can affect this application, the staged bytes and the durable operation record.
2. Read current state and durable effects for the scoped request. Recompute the candidate from the exact bytes to be installed. Rebuild the observation and repeat [Ordered evaluation](decisions.md) inside the boundary. If the prior effect is uncertain, stop and reconcile. Handle a history match as in [Retries and disclosure](apply.md).
3. Proceed only for ready/current and a live independent approval covering this actor, scope, operation and exact output binding. Verify the current right to act and the approval separately. Withhold on missing approval, an unresolved conflict or an unavailable check. Do not turn a host refusal into a new evaluator result.
4. Keep these conditions valid through the effect. Commit all targets, the successor pin and the durable receipt together. Enforce uniqueness of the operation by work and request. The record includes work, request, change, prior and successor pins, and the digest of each installed output. Its storage format is local.
5. Read back the durable outcome. Check the installed contents at the committed version and the matching record. If confirmation is lost or inconsistent, withhold automatic retry and resolve the prior effect from the authoritative store. A subsequent legitimate edit can have superseded the committed version.

A single transactional store is one possible implementation. A lock on a target file does not protect a separate authorization service. If a relevant external fact can change unnoticed before commit, the host cannot claim this boundary. Withhold automatic application and reconcile separately. Partial installation followed by a best-effort repair does not provide this atomic effect.

An uninterrupted sequence of notifications does not establish that the latest change arrived. If current access cannot be established, set access to unknown. If access was established at observation but cannot be protected through the write, withhold the write. A missing approval also prevents the write. An approval must cover the full [binding](encoding.md), including the base and dependencies. Approving only the output bytes is insufficient. Neither condition changes a previously computed local result.

## Retries and disclosure

The pair replay/committed is a local historical observation. The evaluator can reach it before inspecting candidate availability or coverage because no new write is allowed on this path. A matching record never grants permission to apply the proposal again.

Before disclosing either the existence of a match or the receipt, the host must recheck current authorization and permission to see that record. It must validate the submitted proposal, recompute the binding from the complete submitted outputs, and verify that the proposal, candidate and stored change agree for this scoped request. If bytes are unavailable or differ, the record is inconsistent, or permission is absent or unknown, disclose neither the match nor the receipt. Never expose the raw local verdict as a history lookup service.

On a retry, access still concerns the proposed file operation. Permission to view a record alone does not satisfy that check. Maintain both authorizations through release to the specific recipient. Never redirect a delayed reply to a different association. Evaluate a fresh submission under its own association. The operation key remains the same across actors, sessions and restarts.

Where an outward error could reveal protected history, use an indistinguishable response. Tantu specifies no external error envelope. An authorized replay returns the recorded outcome for the earlier version, even if the current head has since changed. It says nothing about whether those bytes remain current.

Compare two otherwise identical requests that cannot be told whether a record exists. A hidden match and an absent record must produce equivalent outward errors. Compare the status, body and response metadata, including any headers. Ignore only variations independent of history, such as a fresh random request identifier. Do not expose a match through a field, a redirect or a cache validator. This comparison does not establish resistance to timing analysis.

A different change under an already committed work and request pair is conflicting reuse. Reject it. If records are discarded without a way to rule out a prior effect, retain uncertainty. Neither a missing reply nor an empty cache establishes that nothing happened.

A negative lookup cannot rule out a pending attempt that can still commit outside the same uniqueness check. Never allocate a fresh request to bypass an unresolved outcome.

## Changed work state

For recheck/head, keep the candidate available while reviewing dependencies at the new head. Even if its bytes are reusable, a proposal against that new pin needs a new request identifier, a recomputed change and an approval for the new operation. Do not transplant approval or silently replace base. A hold requires resolution of the missing or changed facts before reconsideration. A reject prevents application of the rejected attempt.

## Commit failure tests

The [host checks](host-tests.md) give interruption points and durable outcomes. Check [the lifetime of an approval](evidence.md) and [receipt retention](receipts.md) against the same operation.
