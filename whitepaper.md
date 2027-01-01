# Tantu white paper

Ailin Sun｜Bindu

Published by SILT LLC under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). [Code and examples](https://github.com/tantuprotocol/specification/blob/main/LICENSE-SCOPE.md) use Apache-2.0.

Tantu is a protocol for preserving consistent action across agents with different knowledge.

An agent needs only the facts that can change its next action. The system must also preserve distinctions that could change a later action. The [finite decision rules](https://tantuprotocol.org/versions/2026-12-30/) identify those distinctions. The [local execution rules](https://tantuprotocol.org/docs/2026-12-30/local-execution/#finite-local-execution) govern how a host obtains a result. A [file update](https://tantuprotocol.org/versions/2026-12-28/) still requires separate approval.

## When correct decisions conflict

Two workers check whether each can retire its copy. Both see two copies. If they act on their old observations, neither copy may survive. A store that tests for another live copy at the moment of removal can preserve the last one. It still needs a reliable definition of a live copy. A historical upload receipt alone cannot prove present availability.

For a whole group, compare every permitted order, including every point where work might stop. Check the effect and reply of each action, the shared constraints at every step, and the future after the same subset completes. Three copies show why checking only pairs can fail. Any two retirements leave a copy. All three together do not.

To find which actions need coordination, start with single actions and test successively larger groups. Record a failing group only if each of its proper subsets passes. When every subset can run first, a larger group containing that failure has the same possible failing prefix. It can be skipped. This procedure assumes a fixed, complete model. A different set of starting states can produce a different list.

The [executable checks](https://github.com/tantuprotocol/specification/blob/d350f74bfbd8929d2b49b612130647b440578a47/execution_checks.py) compare a finite search with a counting rule on 28,501 nonempty retirement groups across one to nine workers. They also use two SQLite connections, seven nonempty starting states, three worker pairs and six schedules per pair. Twelve of the 126 schedules lose the last copy with a separate check. An atomic conditional update loses none. These synthetic counts give a counterexample and a bounded test, not a failure rate or a guarantee across independent stores.

## When one answer hides two futures

A reader asks whether a revision matches. With access denied, both match and mismatch give the same refusal. The reader needs no revision bit and must learn nothing about it. A trusted keeper may still need the bit. If a later grant permits comparison and the earlier revision cannot be obtained again, the two histories now require different answers.

In this four-state example, the current read has three outcomes. Allowing a later grant separates all four states for a keeper with no outside source. The keeper can use two bits for the four classes, or one additional bit if access remains independently available. This counts abstract state only. Retention still requires permission. Skipping a transmission requires an agreed plan that both sides can select from authorized shared facts.

## Why six retry replies need 18 states

Suppose a worker restarts before it knows whether a file update succeeded. A refusal tells it nothing about the prior commit. To find the distinctions a keeper needs, consider this finite model on a disposable copy.

The state records five facts. A commit is present or absent. Access is denied, unknown or granted. The reader may or may not see the reply. The target matches or differs. An unrelated note is on or off. These give 2 × 3 × 2 × 2 × 2 = 48 states. Eight commands set access, visibility or target match to any of their values, or toggle the note. Each returns the same acknowledgement. A ninth command retries the operation. Use the first applicable row.

| Condition | Reply | Change |
| --- | --- | --- |
| Access denied | Denied | None |
| Access unknown | Wait | None |
| Reply hidden | Hidden | None |
| Already committed | Recover | None |
| Target differs | Recheck | None |
| Otherwise | Install | Record the commit |

Group states by the replies to each command and the previous group of each successor. Starting from one group, successive passes give 6, 14, 18 and 18 groups. The note never affects a reply. Before commit, access, visibility and match distinguish 12 classes. After commit, match no longer matters and 6 remain. With no other source of information, four fixed bits distinguish only 16 classes. Five suffice.

Try this sequence in the model. Retry, grant access, retry, allow disclosure, retry. The three observed replies distinguish all 18 classes. Changing real permissions for a diagnostic would expose information. The model only measures memory and does not grant authority to write.

## What approval and delivery preserve

A receiver approves the bytes in a named slot. If the slot is mutable, a second writer can change the content after approval. Each method installed all 27 clean inputs. The fault test changed one approved byte while preserving the slot name.

| Evidence checked before installation | Wrong installs in 27 substitutions |
| --- | --- |
| Slot name alone | 27 |
| Native transaction with independent binding to approved bytes | 0 |
| Tantu with the same independent binding | 0 |

On clean inputs the native transaction was faster in all 60 paired blocks. The timing excluded wide-area transport, model work and durable flushing. The safety difference came from checking the approved bytes.

A separate test asked a receiver without the sender’s lookup table to reconstruct 135 proposals. A local key alone resolved none. A Tantu record and a format agreed in advance by the two parties each preserved all 135. A retained encoding must recover every proposal field under the required authority. Identical proposals can have different execution histories. Recovery also needs trustworthy evidence of what already committed.

Two providers returned 16 correct packages on reduced maintenance tasks. The test recorded 368 binary judgments over 46 repeated positions and 64 matching local readbacks across four delivery paths. Replays added no model observations. Overlapping work, reused context and interface delays prevent ranking the providers by elapsed time. Only one provider reported token counts, so combined token savings are unknown.

## Compute where the state lives

A developer edits a page and restores its previous contents. A publisher comparing the two endpoints can omit the page. An auditor still needs both events. In the history studied here, 124 paths changed and 123 differed at the endpoints. The one path that returned to its starting state illustrates why answering a read and retaining a history are different tasks.

A host can evaluate a pure read directly or verify that an earlier result still applies. Within one live batch it can also share a completed read for the same immutable observation, with the same scope, purpose and authority. A changed grant, uncertain dependency or replaced snapshot stops the read. An independent review cannot be satisfied by repeating the previous answer.

## What local verification saved

The study used 137 real file changes across 24 revisions. Three tasks computed net changes, accounted for deduplicated objects and located paths touched in later revisions. Each task required two cooperating modules. Two independent GPT-6.3 Astra XHigh sessions per task received the requirements without the records, expected answers or other implementations.

All 276 contiguous intervals covering at least two revisions were split into three sets of 92. The first two sets compared fresh and reused programs. Both programs then ran against the third set. All 828 task and interval comparisons agreed. The check preserved column order and duplicate rows, ignored row order and checked that inputs were unchanged. Agreement on these inputs does not prove equivalence for arbitrary programs.

| Execution path | Measured communication | Model calls |
| --- | --- | --- |
| Send the original records for each evaluation | 213,844 bytes | 6 |
| Read the same records at the verifier | 34,120 bytes | 6 |
| Read locally and reuse the first programs | 24,785 bytes | 3 |

The source records occupied 30,018 bytes. The verifier built the intervals locally. Reading the records at the verifier saved 84.04% of measured communication. Reusing programs on the second set brought the saving to 88.41%. If only the optimized path pays to move the initial state once, the saving falls to 74.37%. The verifier still read 180,108 bytes locally across six evaluations.

The totals include task text, submitted code, ledger message bodies, reuse receipts and verifier input and output. They exclude provider traffic and operating system overhead. Storage for one copy of the records, the ledger, programs and receipts fell from 188,985 to 165,403 bytes. Provider token counts were unavailable.

Summed task time fell from 154.13 to 77.40 seconds. The comparison combines measured scheduling and verification with observed waits for the independent model runs, sharing the first round across paths. This sum is different from elapsed time for a parallel batch. Four alternating transport comparisons showed no consistent speedup in verification alone.

## Where zero stops

In a separate host trial, three scheduled batches each processed fourteen reads. Twelve returned the verified result, including six shared evaluations, and two required rechecking. The repeated indexed batch wrote zero new snapshot bytes. It still exchanged a 628-byte request and a 2,531-byte receipt and took 13.051 seconds including the scheduler wait. The original path took 12.791 seconds. Skipping a copy, a computation and an exchange are distinct claims.

## One decision, three ways to obtain a fact

A build requests a particular feature setting. A reviewer knows the requested value `a` and needs to flag a mismatch with the artifact’s setting `b`. Both values are Boolean. For either value of `a`, two artifacts remain possible. Exactly one requires a warning.

The reviewer could receive `b` from the producer, use a previously retained observation of `b`, or inspect a local artifact. These choices are interchangeable only while they refer to the same immutable artifact and the observation is current and authorized. If a selected observation becomes stale, the receiver must hold the decision. Using a different source requires a valid plan for that source.

| Selected observation | C, new payload bits | M, retained bits | K, probe cost | Example priority order |
| --- | --- | --- | --- | --- |
| Producer sends the setting | 1 | 0 | 0 | `MKC` |
| Reviewer retains the setting | 0 | 1 | 0 | `CKM` |
| Reviewer reads the artifact | 0 | 0 | 1 | `CMK` |

The entries are calculated for this example. They exclude the cost of establishing the agreement and obtaining or refreshing the retained value. Each order minimizes its first letter first. None of the three plans is cheaper in every dimension. If the validated view already determines the outcome in every possible case, all three incremental costs can be zero.

## What makes a decision sufficient

List the possibilities consistent with the receiver’s knowledge. Give each one its required effect and permitted reply, including the reason. Any pair with different outcomes needs at least one distinguishing observation. Otherwise a receiver would see the same input twice and have to produce different answers. Conversely, when each observation tuple maps to exactly one outcome, a lookup suffices. No additional model judgment is needed for that particular mapping.

The profile checks each static subset of the authorized observations against this condition. Jointly ranking the selected values counts repeated information once within each channel. Disclosing a raw build log might also settle the question, but it could reveal differences the reviewer may never see. The profile excludes observations that split a protected class.

## What must survive the next action

Suppose the reviewer can also reset the requested setting to zero before comparing again. The states `(0,0)` and `(1,1)` both match today. Resetting the request and comparing again separates them. A saved “match” alone loses that distinction.

For a finite deterministic model, the first refinement separates states by the outcomes of one action. Each further pass also separates states whose successors can be distinguished by a longer sequence. At a fixed point, every action yields the same outcome within a block and leads to a single successor block. Induction extends this property to every permitted finite sequence. Merging any two different blocks would lose at least one such sequence.

Here the four possibilities need four autonomous states. If the reviewer can rely on `a` independently, retaining `b` adds just one bit. These are different accounting boundaries. Mandatory receipts, evidence and audit history remain subject to their original retention rules.

## Run the four-state example

Copy this block into a Python 3 file and run it locally. It builds a valid synthetic input for each priority order. The state order is `00, 01, 10, 11`. Action zero compares the settings, action one resets the request in the model. The example tests all eight subsets for each read, then computes the four future blocks. It uses no network or model calls.

```python
from itertools import product

states = list(product((0, 1), repeat=2))
a, b = [list(v) for v in zip(*states)]
rows = [[[i, 0, x ^ y], [y, 1, 0]]
        for i, (x, y) in enumerate(states)]
case = dict(profile="tantu/2026-12-30", rows=rows, known=a,
            allow=[0, 1, 2, 3], goal=0, order="CMK",
            columns=[dict(kind=k, values=b, cost=int(k == "K"))
                     for k in "CMK"])

def rank(keys):
    codes = {}
    return [codes.setdefault(key, len(codes)) for key in keys]

def targets(model):
    goal, actions = model["goal"], model["rows"]
    if goal != "future":
        return [tuple(row[goal][1:]) for row in actions]
    blocks = [0] * len(actions)
    while True:
        refined = rank(tuple((effect, reply, blocks[nxt])
                             for nxt, effect, reply in row)
                       for row in actions)
        if blocks == refined:
            return blocks
        blocks = refined

def choose(model):
    # Only the two actions and three binary sources in this example.
    if (model["profile"] != "tantu/2026-12-30" or model["rows"] != rows
            or model["goal"] not in (0, 1, "future")
            or sorted(model["order"]) != sorted("CMK")
            or model["columns"] not in ([], case["columns"])):
        raise ValueError("Outside this four-state example")
    cols, known, allow = model["columns"], model["known"], model["allow"]
    if len(allow) != 4 or len(known) != 4:
        raise ValueError("Expected one code per state")
    target = targets(model)
    protected = {}
    for i, group in enumerate(allow):
        facts = (known[i], target[i]) + tuple(c["values"][i] for c in cols)
        if protected.setdefault(group, facts) != facts:
            return "HOLD"

    plans = []
    for mask in range(1 << len(cols)):
        selected = [c for j, c in enumerate(cols) if mask & (1 << j)]
        table = {}
        for i, value in enumerate(known):
            key = (value,) + tuple(c["values"][i] for c in selected)
            if table.setdefault(key, target[i]) != target[i]:
                break
        else:
            # Each source here has width or probe cost one.
            cost = [int(any(c["kind"] == k for c in selected)) for k in "CMK"]
            priority = tuple(cost["CMK".index(k)] for k in model["order"])
            plans.append((priority, mask, cost, table))
    if not plans:
        return "HOLD"
    _, mask, cost, table = min(plans)
    return mask, cost, table

for order, expected in (("MKC", 1), ("CKM", 2), ("CMK", 4)):
    model = dict(case, order=order)
    mask, cost, table = choose(model)
    assert mask == expected
    for x, y in states:
        assert table[x, y] == (0, x ^ y)
    assert table.get((1,), "HOLD") == "HOLD"  # Missing a required bit.
    print(order, mask, cost, table[1, 0])

_, _, keeper = choose(dict(case, goal="future"))
assert [keeper[s] for s in states] == [0, 1, 2, 3]
print("future", [keeper[s] for s in states])
assert choose(dict(case, allow=[0] * 4)) == "HOLD"
assert choose(dict(case, columns=[])) == "HOLD"
known_reply = [x ^ y for x, y in states]
assert choose(dict(case, known=known_reply))[0] == 0
print("protected split and missing source", "HOLD", "HOLD")
```

The three printed masks are 1, 2 and 4. Costs always appear in `[C, M, K]` order, even when the priority changes. The keeper prints `[0, 1, 2, 3]`. A forbidden distinction or a missing source gives `HOLD`. The first occurrences of `b` are zero then one, so the rank codes are the bits themselves. For `a = 1` and `b = 0`, every order should return effect zero and reply one. A required zero bit has a value. An absent bit cannot stand in for it.

The code is a small independent check of this fixture. It assumes the agreement and the authorized columns have already been validated. A production receiver must also enforce the profile’s checks for invalid models, expired authority, missing observations and impossible combinations.

## Where savings can disappear

A zero-width payload saves a message only if the transport can omit it. A remote probe, an acknowledgement or a permission refresh still counts as communication. Reusing a local judgment saves a model call only if the job permits that judgment to be reused. Independent review and live authorization remain separate obligations.

To test the effect on development work, compare each proposed plan with a full-information control on the same frozen inputs. Withhold the condition labels and expected outputs from the participants. Compare the exact permitted replies, reasons, effects and replay behavior before reporting savings. Count preparation, transport bytes, retained state, authenticated checks, retries, model calls, provider-reported tokens and end-to-end time separately. Unavailable measurements remain unknown.

The minimum established here is relative to a declared finite model, available observations and a fixed cost order. An omitted possibility can invalidate the result. The example supplies no estimate of performance on other tasks.

## Check another implementation

The following input is the four-state case above. The expected output for the read is a pair of codes in the order effect, reply.

```json
{"profile": "tantu/2026-12-30",
 "rows": [[[0, 0, 0], [0, 1, 0]], [[1, 0, 1], [1, 1, 0]], [[2, 0, 1], [0, 1, 0]], [[3, 0, 0], [1, 1, 0]]],
 "known": [0, 0, 1, 1], "allow": [0, 1, 2, 3], "goal": 0, "order": "CMK",
 "columns": [
  {"kind": "C", "values": [0, 1, 0, 1], "cost": 0},
  {"kind": "M", "values": [0, 1, 0, 1], "cost": 0},
  {"kind": "K", "values": [0, 1, 0, 1], "cost": 1}
 ]
}
```

For `CMK`, expect mask 4 and cost `[0,0,1]`. For `MKC`, expect mask 1 and cost `[1,0,0]`. For `CKM`, expect mask 2 and cost `[0,1,0]`. In every case the read outputs are `[[0,0],[0,1],[0,1],[0,0]]`. With goal `"future"`, expect blocks `[0,1,2,3]`. With no columns and the original known values, expect HOLD. With the original columns and all four allow codes changed to zero, expect HOLD because the observations split a protected class.

## Independent checks and historical replay

The finite decision implementation and an independent Python algorithm using pairs of states agreed on 1,187 inputs spanning valid, infeasible and malformed cases. The comparison found **zero differences across 5,249 decoding checks and 10,452 transitions in 817 state machines**. These checks cover the tested cases. They cannot establish the completeness of a host’s observations.

A separate read-only replay used 72 frozen historical receipts, comprising 52 file checks and 20 tests. Each decision required every condition to hold. A failed local condition settled the result. When local facts left the answer open, a single bit summarized whether all remaining conditions held.

| Information available | Additional logical payload |
| --- | --- |
| One fixed bit per receipt | 72 bits |
| Plan for each validated local view | 55 bits |
| Direct condition check | 55 bits |
| All required facts already validated | 0 bits |

The receiver’s own observations settled 17 decisions. Each plan was fixed for its declared view without consulting the hidden sender state. Compared with one bit per receipt, the conditional plan saved 17 of 72 logical bits, or 23.6%. The direct check also skipped a bit whenever a local condition failed. Establishing the view, requesting a bit or framing the exchange may cost more than the omitted bit. These logical totals provide no estimate of model tokens or network latency.

## Live read-only measurements

A later sample covered 270 receipts, including 52 file checks and 218 tests. It may overlap the earlier 72, so the samples are reported separately. The fixed plan needed 270 logical bits. Conditioning on the validated receiver view reduced that to **90 bits**. Local facts settled 180 decisions. With all required facts already validated, the decision payload was zero.

A separate history read covered 348 records. Four were inactive. Each of two passes over the 344 active records compared a same-machine request path with local evaluation. The request path used 344 requests and 23,048 application-frame bytes per pass. The existing local path and the measured Tantu path both used zero requests and zero application-frame bytes. Independent review remained necessary for 229 records.

| Comparison | Reference median | Tantu median |
| --- | --- | --- |
| Request path, first pass | 1,544 µs | 243 µs |
| Request path, second pass | 809 µs | 127 µs |
| Existing local path, separate comparison | 209 µs | 233 µs |

The large difference came from avoiding a request on the same machine. The existing local implementation was faster in the direct comparison. These measurements exclude public network latency.

## Blinded cross-model decisions

A host coordinated Gemini Helium XHigh and GPT-6.3 Astra XHigh, with Astra connected through a separate session. The models exchanged roles across two random seeds and four rounds. Each round used eight development receipts and two controls with one bit flipped. The 32 historical positions may include repeats. The eight controls are counted separately.

The participants evaluated shuffled, de-identified Boolean conditions. The study measured a decision within development work. It did not test complete programming tasks. Sender A produced an intermediate code and receiver B combined it with its own conditions. In **40 of 40 positions**, the split result, full-input result and held-out label agreed. Every intermediate code also matched its expected value.

| Measurement | Full input | Split decision |
| --- | --- | --- |
| Sender’s original bits or code | 140 bits | 40 bits |
| Model calls | 4 | 8 |
| Prompt text in UTF-8 | 1,184 bytes | 1,888 bytes |

The sender had two conditions per file check and five per test. Across 20 positions of each kind, that is 140 sender-side bits before encoding. Local receiver facts are excluded from both logical counts. The one-bit code reduced that payload by 71.4%. Prompt text grew by 59.5% with the additional calls. The byte count includes Gemini instructions and excludes service framing.

For the two paired Gemini receiver comparisons, full input used 27,203 tokens and 17,275 ms in total. Receiver B used 26,488 tokens and 18,364 ms. Gemini’s two additional sender calls used 26,139 tokens, bringing its split total to **52,627 tokens**. Astra usage was unavailable, so there is no combined token estimate or end-to-end speed claim.

When all required facts are already validated locally and the decision is deterministic, the host can omit model calls for that decision. Independent review and live authorization still apply.
