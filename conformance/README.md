# Test a finite decision

Use Python 3.10 or later and Node.js 22 or later. From the repository root run

    python3 -ISB conformance/check.py
    python3 -ISB conformance/mutations.py

The first command generates 6,486 cases for [tantu/2026-12-30](../finite.md). A Python oracle separates pairs of states, solves the resulting hitting sets and enumerates orders. A JavaScript implementation refines partitions, indexes tuples and traverses reachable prefixes. The programs share no decision code. Both were developed for this publication. This is a cross-implementation check within the project.

| Operation | Cases | What must agree |
| --- | ---: | --- |
| plan | 2,297 | Validation, future blocks, complete frontier, mask and encoding |
| decode | 55 | Exact widths, dictionary ranks, permitted combinations and zero-width absence |
| group | 4,116 | Promised effect and reply, safety at every prefix and future equivalence by completed subset |
| batch | 18 | Proven reuse, miss, uncertainty, review, order and batch lifetime |

The 2,048 binary planner cases cover every two-state, one-action transition table with binary effects and replies, both known partitions, eight menus of three separating columns and both horizons. The cost order rotates. Separately, 4,096 group cases exhaust two states and two actions with binary effects and replies, both starts and both orders. Larger cases sample the space, including a 33-state chain, the 12-column limit and a 1,024-state, 16-action model. The two exhaustive families do not cover every legal model.

## Compare another implementation

Generate input without answers. Run a trusted implementation in a separate environment. Return one JSON object per line, in order, with exactly the fields `id` and `result`. The checker compares decoded values and rejects duplicate keys, extra fields and missing lines.

    python3 -ISB conformance/check.py --emit > inputs.jsonl
    node conformance/planner.mjs < inputs.jsonl > actual.jsonl
    python3 -ISB conformance/check.py --compare actual.jsonl

Use `--answers` for the oracle stream. [corpus.json](corpus.json) pins the two canonical streams. The canonical form uses compact, ASCII-escaped JSON with sorted keys and a final LF per record. To reproduce just one failure, send that input line to your program and compare the corresponding answer. The checker runs six stream controls. The mutation program must detect all ten deliberately faulty implementations.

## Local test adapter

These fields belong to this test harness only. They do not extend any Tantu message. Every input has a unique `id`, an `op` and four trusted `checks` for valid agreement, evidence, continuing permission and release. A missing positive check yields `"HOLD"`. These are synthetic observations, never credentials. The model is the closed object in the specification. There is no implicit profile conversion.

- **plan** takes `model`. Return `{mask, frontier, target, words}` or `"HOLD"`. Each frontier entry is `[mask,C,M,K]` in increasing mask order. Return one target and one word per state in input order. A read target is `[effect,reply]`, a keeper target is its block number. The full table is visible only to the test harness.
- **decode** adds `word`, an array `[known,C,M,K]`. C and M are exact-width bit strings, or JSON null when absent at zero width. K lists the selected observations in column order. Return the sole target or `"HOLD"`. No hidden state index is supplied.
- **group** adds `starts`, `safe` and `actions`. In these fixtures each action index identifies one operation. Check all orders, all prefixes and each starting state separately. Return `"PASS"` if the bounded claim holds, otherwise `"HOLD"`. The adapter covers up to six distinct operations. The claim assumes atomic transitions, once-only identity and complete interference coverage.
- **batch** takes `batches` of requests `[key,independent,evidence,result]`. Keys identify complete bound observations within a batch. A certified hit may reuse the result. A fresh read or conclusive miss requires evaluation. Unknown evidence stops reuse. Independent review always needs a separate evaluation. A null evaluation result means failure. Return `{answers,evaluated}` in request order, with the evaluated keys in execution order, or `"HOLD"`.

A host still has to prove origin, coverage, authority, atomic visibility and recovery. These checks exercise finite decisions, not a live store. The [file-update suite](../README.md#implement-a-file-update-reader) uses another profile and a separate count.
