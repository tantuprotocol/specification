# Handoff recovery

A timeout tells the caller that a reply is missing. The update may already have committed. Preserve the original `work`, `request`, `change` and authenticated association before starting recovery.

This guide describes one scheduling policy. The [ordered decision](decisions.md) stays exactly two fields. Keep retry counts, deadlines and approval state in the host.

## Trace a lost reply

The editor is replacing `page` and creating `preview`. Access is temporarily unavailable. A previous attempt is still outstanding. Step through the observations and watch the number of durable updates.

| Step | Observation | Result | Committed updates | Next action |
| --- | --- | --- | --- | --- |
| 1 | Access is unavailable | hold/access | 0 | The cached grant may be stale. Query the authority again. Keep the proposed files isolated. |
| 2 | Access returns | hold/effect | 0 | The ledger is empty, but an earlier attempt could still commit. Resolve that writer before continuing. |
| 3 | The prior attempt is fenced out | ready/current | 0 | The ledger now confirms no effect. All local checks pass. The host still needs fresh approval. |
| 4 | The reply is lost | Outcome unknown to caller | 1 | The host obtains approval and commits both files with the receipt. The caller sees a timeout. Inspect the same operation key. |
| 5 | A retry finds the receipt | replay/committed | 1 | After checking the submitted bytes and both current permissions, the host returns the original receipt. Neither file is written again. |

A negative lookup is conclusive only if every earlier attempt is excluded from committing later or will use the same protected uniqueness check. Otherwise the effect remains unknown. A new request ID cannot settle the old one.

## Resolve each hold

Each row describes a **local** reason. On any wake-up, rebuild the observation and start at the first decision row. Resolving one condition can reveal another.

| Reason | What to do before evaluating again |
| --- | --- |
| `hold/access` | Query the current authority for this actor and operation. A confirmed denial ends the attempt with `reject/revoked` when the scope matches. |
| `hold/effect` | Reconcile the original operation with the authoritative ledger. Resolve pending writers. An empty cache is inconclusive. |
| `hold/candidate` | Recover the exact output set from protected staging. Recompute the binding over all outputs. |
| `hold/coverage` | Recover the independent inventory. Verify every required source and page at one generation. Rebuild an incomplete proposal. |
| `hold/missing` | Obtain the known missing fact. A failed check cannot serve as evidence of success. |
| `hold/target` | Compare the reviewed target to the current file or confirmed absence. Resolve the conflict before replacing anything. |
| `hold/input` | Refresh the input and review its impact on the proposed files. Regenerate dependent outputs as needed. |
| `hold/decision` | Resolve the applicable decision with its owner. Respect any restriction immediately. |
| `hold/evidence` | Rerun the required check over the exact proposal and review the result. Never copy an older success forward. |

## Schedule follow-up checks

Wake a pending operation on a relevant change. Also schedule a bounded recheck in case the last notification was lost. For a temporary outage, one possible policy waits a random interval up to 1, 2, 4, 8 and 16 seconds on successive probes. Respect the service's rate limits. After five inconclusive probes, preserve the unresolved state and route it to an operator. A retry budget expiring cannot establish permission or absence of an effect.

Coalesce duplicate probes for the same operation. Let independent work continue. Serialize publication against shared state. A changed target or policy needs substantive review. Waiting longer cannot make a mismatch correct.

## Resume or replace a request

For `recheck/head`, keep the candidate isolated and compare the new base with every dependency. Inside an authorized review, show the affected aliases and the reason each needs attention. Keep file names and diffs out of outward errors.

If the proposal changes, first settle the old attempt. Issue a new request with the new binding and obtain [approval](evidence.md) for that operation. If the old operation committed, use [receipt recovery](receipts.md) instead. A successful local replay performs zero writes.
