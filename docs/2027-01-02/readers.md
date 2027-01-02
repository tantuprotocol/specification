# File reader

Test validation before connecting a live data source. Preserve the original bytes during decoding.

## Choose the input

Send a [local frame](schema.md) containing the proposal and baseline observation to the receiving endpoint in an isolated harness. Expect `reject/invalid` and zero state lookups. Send just its [proposal](wire/proposal.json) next. Validation should now reach the observation step.

## Test record isolation

Feed one malformed record followed by a valid record. The second record must still produce its own result. Compare the [transport rules](encoding.md) with the boundary cases below.

## Vary the local observations

Swap one local observation at a time and record the first matching row. Keep the original proposal fixed.

The same requirements apply to readers in any language. Check the [worked example](worked-example.md) and compare [expected decisions](examples.md).

## Check the line boundary

Recompute the byte count after updating a test adapter. The line limit covers the entire local frame, including the keys `proposal` and `now`.

Let `R` be a valid compact proposal padded with ASCII spaces to exactly 131072 bytes. Each row starts with a fresh reader. CR denotes byte `0x0D`, and LF denotes byte `0x0A`.

| Input | Expected behavior |
| --- | --- |
| Single record, R followed by CR | Validate R. Exclude one trailing CR. |
| Single record, R followed by LF | Reject. An LF belongs to the stream adapter. |
| Stream, R followed by CR at end of input | Process one record. |
| Stream, R followed by CR, CR and LF | Reject one overlong record. Only the last CR is excluded. |
| Stream, LF followed by R and LF | Reject the blank record, then process R once. |

Passing this boundary check says nothing about the eventual decision. [Line transport](encoding.md) limits line records only.

## Diagnose a disagreement

If two readers disagree, compare the original octet count, the decoded member names and the first matching decision row. Record whether a lookup occurred. An invalid proposal triggers zero lookups. Never log real file contents or credentials in a test report.

Run the [decision cases](conformance.md) after testing parsing separately.
