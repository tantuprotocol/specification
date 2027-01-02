# File conformance

## Conformance, comparisons and versioning

A producer demonstrates exact outputs for the binding example, including the octet count and digest. A reader demonstrates raw-input validation and both output strings for every decision row. Test pairs of matching conditions to expose precedence errors. Include an escaped duplicate key, a rounded fraction, a final CR, a CR inside the record, an EOF-terminated record and recovery after an overlong record.

An applying receiver additionally demonstrates a changed grant, unavailable evidence, approval for a different output, concurrent retries, loss of a reply, recovery after restart, rollback on failure between targets, and a fault before receipt storage. A separate observer checks persisted bytes, the successor pin, receipt and the count of actual effects. For a valid retry the total remains one committed operation, even when it updated multiple targets.

Demonstrate current access despite incomplete notifications, valid permission at receipt release, and recovery from lost history without a duplicate effect. Observe outcomes independently. Report whether unrelated operations can still complete.

For comparison, a receiver that rejects everything avoids unintended writes but fails the unchanged positive case. Checking the target alone misses a changed decision. Checking only a project pin cannot reveal an external revocation. Include a baseline with transactional preconditions and an independent policy source. If it meets the same requirements, the comparison establishes no extra safety from the proposal alone. Report unintended writes, unnecessary holds, duplicate effects and unresolved observations separately.

Identify the roles, inputs, boundaries, transport and versions covered by a claim. Local evaluation does not demonstrate transport compatibility. A second language in one repository does not establish independent deployment. An interoperability claim needs actual exchange and observation of outcomes across the implementations it names.

Only the specified version is recognized. Reject any other spec value. Changes to binding, decision order or permissible effects require a distinct version identifier and migration examples. Never silently reinterpret an old proposal or downgrade an unsupported one. Existing transports may carry the proposal if they preserve the validated semantics. A relay that discards duplicate keys or exact numbers before any original-byte validation cannot establish reader conformance.

## Independent verification

Keep at least one set of inputs out of implementation development. Report disagreements and unresolved cases. For an interoperability test, compare the same operation across independently run deployments.

## Hold the proposal fixed

The test kit generates 18,432 combinations. Half deliberately add an invalid field. The other 9,216 use one proposal and yield 16 distinct verdict and reason pairs. For each of the ten fields in `now`, two cases agree on every other field and require different results.

This test shows that each field can matter. It does not require a fresh lookup of every field for every decision.

## How much of a validated view settles the result?

Group the 9,216 complete, structurally valid cases by successive fields. Start with work, access, effect, record, candidate and coverage. Then take assets, checks and decisions together to preserve missing-alias priority. Take head last. Stop when every case in the group requires the same verdict and reason.

This counts 17,218 field values across the table, compared with 92,160 for reading ten values each time. Half of these synthetic cases differ in work scope. The count describes this distribution only. It excludes validation, planning, authorization and host checks. It measures neither network traffic nor elapsed time. Always validate the entire supplied frame first. A uniform sample alone cannot justify skipping evidence on a live request.

## Run the decision cases

[Run the test kit](checks.md) for all 17 rows, 18,432 combinations and 11 byte boundaries. Test [host effects](host-tests.md) separately.

Save [decisions.json](wire/decisions.json) in a working directory. The fixture holds one proposal, a baseline observation and 17 cases in decision order. Start each case from the baseline. Replace the named top-level fields of `now` in full. Do not merge nested maps.

For each case, pass only `proposal` and the modified `now` to your **local** adapter. Store its return values in a JSON array in case order. Keep the expected answers out of the adapter. Case 1 intentionally contains a contradictory observation.

To prepare the inputs, run this Python 3.9+ example in the same directory. It prints one compact frame per line. Only the synthetic fixture is decoded here.

```python
from pathlib import Path
import json

fixture = json.loads(Path("decisions.json").read_bytes())
for case in fixture["cases"]:
    now = {**fixture["now"], **case["replace"]}
    frame = {"proposal": fixture["proposal"], "now": now}
    print(json.dumps(frame, separators=(",", ":")))
```

Save the array of results from your adapter as `actual.json` in the same directory. Run this comparison with Python 3.9 or later. It checks already decoded results from your test harness. It does not evaluate proposals or validate raw protocol input.

```python
from pathlib import Path
import json

cases = json.loads(Path("decisions.json").read_bytes())["cases"]
actual = json.loads(Path("actual.json").read_bytes())
if not isinstance(actual, list) or len(actual) != len(cases):
    raise ValueError("Expected one result per case")

failed = [
    case["row"] for case, result in zip(cases, actual)
    if result != case["expected"]
]
print("Mismatched rows", failed)
```

For matching results the output is `Mismatched rows []`. Change one result in a local copy to check that the comparison reports its row. Next, test [reader boundaries](readers.md) and check the durable effects at the host.

## Report a result

Record which role and wire version were tested. Identify both implementations and the transport for an interoperability claim. Separate local decisions from durable effects.

```text
Wire identifier     tantu/2026-12-28
Role                reader
Implementation      <name and revision>
Transport           <record framing>
Inputs              <fixture and independent cases>
Mismatched rows     <row numbers or none>
Observation calls   <count for invalid proposals>
Host effects        <observed counts or untested>
Unresolved cases    <remaining gaps>
```

[Report a discrepancy](https://github.com/tantuprotocol/specification/issues) with a minimal synthetic input and the expected and actual results. Do not publish credentials, personal data or private proposals.
