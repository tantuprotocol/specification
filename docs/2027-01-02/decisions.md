# Decision order

## First matching rule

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

Row 1 applies to both the proposal and the supplied observation. For example, 257 entries in any one of now.assets, now.decisions or now.checks yield reject/invalid even if the operation was previously committed. Return this result for malformed input. Do not turn it into a host exception.

For row 11 require every key of proposal.writes and proposal.reads in now.assets, every key of proposal.decisions in now.decisions and every key of proposal.checks in now.checks. A present null counts as present. For rows 12 through 15 compare the values at these same keys in the respective maps. A null and a digest differ. Row 16 compares all pin components.

The shorthand ready/current means the following result.

```json
{"verdict":"ready","reason":"current"}
```

## Compare conditions

Keep the proposal fixed. Vary current access, the earlier attempt, candidate files, coverage, the target and an input. Use the first matching rule above. [Open the controls](decisions.md).

## Overlapping conditions

Reset between cases. Set the two controls in each row and leave the others unchanged.

| Conditions | Rows | Local result |
| --- | --- | --- |
| Current access → Revoked, Earlier attempt → Same change committed | 3 before 6 | `reject/revoked` |
| Applicable rules → Required check missing, then change Current page or Other input | 11 before 12 or 13 | `hold/missing` |
| Earlier attempt → Same change committed, Candidate files → Unavailable | 6 before 8 | `replay/committed` locally. [Withhold the match and receipt](apply.md). |

## Actions by verdict

| Verdict | What the host does next |
| --- | --- |
| `reject` | Stop this attempt. Correct invalid input or resolve the denial before making a new attempt. |
| `hold` | Preserve the proposal. Resolve the specific uncertainty or mismatch, then evaluate again. |
| `replay` | Check the submitted bytes and the caller’s rights before releasing the historical result. Never repeat the write. |
| `recheck` | Review the new head. A rebased proposal needs a new request, binding and approval. |
| `ready` | Reevaluate under the [commit boundary](apply.md) and require independent approval. |

Use the [17 cases](wire/decisions.json) to check both output strings.

[Resolve each hold](recovery.md) before reevaluating the proposal.
