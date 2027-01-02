# Finite decision checks

## Scope of conformance claims

Optimality covers only the declared finite possibilities, fixed menu, static subsets, tuple codes and cost order. Report protocol setup, framing, mandatory durable history, planning, lookup, local checks, retries and model use separately. Zero C means no additional decision payload under the agreement. Total zero communication additionally requires no external observation, synchronization, invocation, acknowledgement or other exchange for the decision. Zero K means no selected probe. No claim of zero machine work follows.

## Cost and conformance

Implementation guidance. Let D be the cost of a fresh evaluation, V the cost of checking a prior result and h the probability of a conclusive hit. If every miss leads to the same fresh evaluation, checking costs V + (1 - h) D in expectation. Checking is cheaper when V is less than h times D. Measure using a single agreed unit and include evidence access. This estimate cannot change the selected facts or override HOLD.

Compare each admissible route with the protected reference result on the same inputs. Test a valid hit, a conclusive miss, a changed grant, a replaced snapshot, an independent review, a duplicate read and a repeat in a later batch. Report communication, retention, local work, retries, model use and time separately.

## Test a planner

Use the [four-state input](finite-example.md) with profile `tantu/2026-12-30`. Record the selected mask, costs in C, M, K order, four effect and reply pairs, and future blocks. A different profile requires a separate agreement.

## Compare implementations

The [finite suite](https://github.com/tantuprotocol/specification/tree/docs-2027-01-02-r2/conformance) compares 6,486 cases. Python computes the expected answers. A separate JavaScript planner reads the test inputs without the answers.

Download the [source archive](https://github.com/tantuprotocol/specification/archive/docs-2027-01-02-r2.zip) and open its root directory. Use Python 3.10 or later and Node.js 22 or later.

    cd conformance
    python3 -ISB check.py

The suite checks 2,297 plans, 55 decodes, 4,116 action groups and 18 batch cases. To compare your own implementation, export the inputs and return one answer per line. Host authority and atomic storage need separate evidence.

[Verification runs](https://github.com/tantuprotocol/specification/actions/workflows/verify.yml) · [Changes](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r2/CHANGELOG.md) · [Commit and manifest digest](manifest.json)

## Isolate a planner failure

Start from two states with the same allow code, known value, one zero-cost C column with identical values and a single action returning the same pair in both states. Keep both transitions self-loops. Each row changes one fact from this baseline.

| Change | Expected behavior |
| --- | --- |
| No change | Empty mask |
| Change one known value | HOLD because the validated view splits a protected class |
| Change one C value | HOLD because an offered observation splits the class |
| Change one reply | HOLD because the target splits the class |

## Check execution rules

Review the pinned [execution_checks.py](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r2/execution_checks.py). Save it locally and run `python3 execution_checks.py` in an isolated working directory. Expect the test runner to finish with `OK`. Compare your implementation against the same cases. A successful reference run alone only checks the example.

For the optional [concurrency claim](coordination.md), include a group that passes every pair and fails as a whole. Record the first failing prefix and the result after coordination.

## Report test results

Include the exact profile and model, cost order, authorized columns, plan, expected and observed results, refusal cases and optional capabilities exercised. Report [file reader tests](checks.md) separately.
