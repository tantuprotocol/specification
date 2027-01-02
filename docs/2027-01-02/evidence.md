# Evidence and approval

Which facts remain valid from the moment of observation through commit?

## Choose an observation boundary

| Observation | What it establishes | Appropriate use |
| --- | --- | --- |
| Cached result with a timestamp | A source gave an answer in the past. | Prepare a candidate or schedule a refresh. |
| Authoritative read at a named generation | The answer was current at that read, subject to the source's consistency guarantee. | Build the local observation. |
| Conditional commit protecting all dependencies | A change to any protected fact invalidates publication or is ordered after it. | Apply only with live access and separate approval. |

There is no universal safe cache lifetime for file updates. Even a zero-second cache leaves a gap between two independent calls. Use a monotonic clock for retry budgets. If the authority uses expiry times, account for its clock uncertainty through commit. If the grant might already have expired, current access is unknown.

A generation number helps only if the authoritative system enforces it. In one store, compare the grant generation, policy inventory, base and evidence inside the same transaction as the write. An unrelated service can revoke permission while that transaction is open. If the store cannot coordinate with that service, withhold automatic application.

## Lose the last notification

Suppose a receiver has seen grant 41. The authority revokes it at 42 and no later message arrives. There is no sequence gap for the receiver to detect.

1. Resolve the authenticated actor, work and requested operation independently. Consult the authority even if the local stream looks healthy.
2. A current denial yields `reject/revoked` for a valid in-scope request. An inconclusive answer yields `hold/access`. Neither permits a write.
3. If the grant is current, establish the inventory independently. Check each required source, pagination boundary, generation and end marker. Restart a mixed-generation scan.
4. If the inventory is uncertain or the proposal omits an applicable rule, set `coverage` to `unknown`. If a known check has no result, omit that value. Apply the [full priority order](decisions.md).

Isolate only work whose dependencies cannot be established. Verify separately that an unrelated scope can still progress.

## Bind approval outside the proposal

For a human decision, present the reviewed diff, base, scope and complete target list. Store the decision under the authenticated actor, work, request and full `change` digest. Record the approver's authority, validity period and grant generation privately. Invalidate an approval tied to an earlier grant if access is withdrawn and restored.

The host can resolve a signed approval reference through an authenticated channel. Check its issuer, intended recipient, validity, revocation and binding to the operation. Treat a missing approval as a host stop even after `ready/current`. The evaluator has no `hold/approval` row. Inserting the resulting approval into the already bound proposal would change what was approved.

[Workload identity](https://spiffe.io/docs/latest/spiffe-about/spiffe-concepts/) and [proof of possession](https://www.rfc-editor.org/rfc/rfc9449.html) for OAuth tokens can help authenticate a caller. The host still determines who may approve this particular change and who may see its [receipt](receipts.md).

## Preserve the checked bytes

Resolve aliases through a trusted inventory. Freeze the exact output set or use immutable object versions. Stream each file through SHA-256 in byte order and bind the resulting digests as specified in [Binding the proposed contents](encoding.md). Install from that protected snapshot. Reopening a mutable path after hashing it can install different bytes. A tree hash cannot replace the file digest for file updates.
