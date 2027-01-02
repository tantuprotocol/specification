# Host conformance tests

What would an independent reader see if the host stopped halfway through a two-file update? Count complete committed operations and inspect both targets, the pin and the receipt. Counting success replies can miss a commit or count it twice.

## Set up the host tests

Use the [example proposal](worked-example.md) in a disposable transactional store. Keep authorization, evidence, versioned file bytes, the head and the receipt inside the protected boundary. Read the results from a separate connection after each interruption.

The following observations come from local Python and SQLite tests with synthetic data. The tests used separate processes for interruption tests and reopened the database. The [reader test files](checks.md) test a different layer.

| Intervention | Observed result |
| --- | --- |
| Submit the same operation 12 times concurrently | One commit and 11 local replays. |
| Race two approved changes on one key | One commit and one `reject/request_reused`. Either change can win. |
| Stop between targets, then in a separate run before recording the receipt | Zero partial effects in either reopened store. Each recovery ended with one complete effect. |
| Stop after commit and before replying | One effect on reopen and one after retry. |
| Drop the last revocation notice | The current authority returned denial. An unavailable authority left access unknown. Zero affected writes. Independent work completed in both runs. |

## Distinguish uncertainty from failure

Leave one earlier writer capable of committing after a negative lookup. Make both access and history unavailable. Restore access first. The decision moves from `hold/access` to `hold/effect`. Keep it there until the earlier writer is excluded and the history reconciled.

Revoking and restoring the grant invalidated the old approval. The receiver could still return `ready/current` while the host withheld the write. Only a fresh approval permitted publication. [Walk through recovery](recovery.md).

## Test disclosure separately

Compare hidden history with absent history under each of five conditions. Omit a staged file, remove its final LF, add an extra file, withhold permission to view the record or make that permission unknown. The response bytes matched in all five pairs. Test response timing separately.

## Run a control comparison

Repeat the same operation directly with the same transaction, access checks, approval and policy protection. For unchanged state, revoked access, an access outage and changed policy, both paths committed **1, 0, 0 and 0** times respectively.

The store provides atomicity. Tantu gives participants a portable description of the reviewed proposal and a common way to compare observations. We inspected the stored effects after local process interruption and retry.
