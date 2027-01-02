# Try a handoff

All twelve examples use the same proposal. Change what the receiver observes and compare the results. The examples use synthetic data and precomputed decisions. No files are written.

| Fixture | Scenario | Changed facts | Rule | Local result | Interpretation |
| --- | --- | --- | --- | --- | --- |
| 1 | Instructions changed | now.decisions.policy | 14 | hold/decision | A governing rule changed. Review the change under the current rules. |
| 2 | Everything still matches | No changes | 17 | ready/current | The host must recheck the facts and verify independent approval at commit. |
| 3 | Another file changed | now.head.revision | 16 | recheck/head | Review the new version. A new base needs a fresh request, binding and approval. |
| 4 | Permission withdrawn | now.access | 3 | reject/revoked | The proposal is unchanged. Access was revoked. Leave the files untouched. |
| 5 | The target is missing from the lookup | now.assets.preview | 11 | hold/missing | The receiver cannot establish whether the preview exists. Check before creating it. |
| 6 | An input changed | now.assets.source | 13 | hold/input | Review the changed input before preparing a new proposal. |
| 7 | A review changed | now.checks.review | 15 | hold/evidence | The original review no longer matches. Obtain current evidence. |
| 8 | A receipt was lost | now.effect, now.record | 6 | replay/committed | Verify the submitted files and current permission to read the receipt. Never repeat the write. |
| 9 | The proposed output changed | now.candidate | 9 | reject/changed | The output bytes differ from the proposal. Stop this attempt. |
| 10 | The list of rules is incomplete | now.coverage | 10 | hold/coverage | Wait until the receiver can verify which rules apply. |
| 11 | The target changed | now.assets.doc | 12 | hold/target | The destination contains a different edit. Preserve it while reconciling the changes. |
| 12 | Permission cannot be verified | now.access | 4 | hold/access | The authority did not answer. Check access again before relying on this operation. |

## Compare verdicts and reasons

Switch from **Everything still matches** to **Permission withdrawn**. Choose **Permission cannot be verified** next. Changing only `now.access` produces `ready/current`, `reject/revoked` or `hold/access` respectively.

For two simultaneous changes, [combine observations](decisions.md) and identify the first matching row.

## Test data

Compare the [twelve frames](resources/pairs.json) with the [expected decisions](resources/outcomes.json) in file order. These frames use placeholder digests to isolate the decision rules. The [binding example](encoding.md) uses the actual output bytes.

## Compare all 17 outcomes

The interactive scenarios illustrate selected cases. The [decision fixtures](wire/decisions.json) cover every row using the worked proposal. They have a different format from the twelve frames above. [Run them locally](conformance.md) to compare a reader with the expected results.

[Report a discrepancy](conformance.md) with the scenario and observed outcome.
