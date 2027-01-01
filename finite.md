# 2026-12-30 · Finite decisions

SILT LLC · [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0)

This specification defines decisions between already bound observers. A receiver needs a distinction exactly when two possibilities that it cannot separate require different protected outcomes. A keeper needs the distinction if any permitted future action sequence can reveal it. A probe is dispensable if the remaining observations still separate every required pair.

## Agreement

Both ends MUST explicitly agree on tantu/2026-12-30, the exact immutable model, actor, purpose, observer, authority epoch, freshness window and cost order. Absence, ambiguity, expiry, conflict or a changed binding MUST stop execution (HOLD). A HOLD is a local refusal, never an inferred negative answer. A prior receipt, silence or cached agreement cannot confer live authority. No implicit upgrade, downgrade or reinterpretation of a tantu/2026-12-28 record is allowed. A host using tantu/2026-12-28 MUST preserve its exact bytes, reason, ordering, replay and commit rules. Independent review obligations survive optimization.

## Model

The local interchange value is a closed record {profile, rows, known, allow, columns, goal, order}. Arrays are ordered, dense and zero based. Scalar codes are integers 0..65535. Reject unknown fields. rows contains 1..1024 states and 1..16 actions per state, rectangular and total. Each cell [next, effect, reply] identifies a state and codes for the entire protected effect and permitted reply including any observable reason. Use explicit refusal transitions for prohibited actions. goal is an action index for a read decision or the string future for the trusted keeper. known and allow each contain one code per state. known is the receiver's already validated view. Equal allow codes forbid further distinction by optional observations and output. known MUST respect allow.

At most 12 columns are offered. Each is {kind, values, cost} with one code per state. kind C denotes a one-way sender observation, M a retained observation and K a pure local probe. Cost is zero for C and M and a positive integer code for K. Each column MUST be realizable at its declared location, independently authorized, current and constant within each allow class. The host MUST certify coverage, provenance and availability before planning. No table may use a hidden live state identifier as a receiver input. order is a permutation of CMK expressed as three letters.

## Equivalence and choice

For a read, the target is [effect, reply] at the selected action. For future, start all states in one block. Repeatedly group by the ordered vector of [effect, reply, successor block] for every action until stable. Number groups by first occurrence starting at zero on every pass. The target is the final block number. The quotient is the minimum autonomous memory for all declared futures without reacquisition. Use it only within its authorized boundary. A read alone MUST NOT justify forgetting history. If targets split an allow class, HOLD.

Consider every static subset of columns in ascending integer mask order with column zero the low bit. A subset is feasible exactly when equal tuples of known and selected values always imply equal targets. For C and M separately, rank distinct selected tuples by first appearance in state order. Width is the least integer b with 2^b at least the tuple count. K is the sum of selected probe costs. Keep the least mask for each nondominated [C,M,K] triple. Choose the lexicographically least triple in order, then the least mask. If none is feasible, HOLD. The plan MUST be fixed independently of the actual hidden state.

## Execution

Use each selected tuple in column order. Encode C and M ranks as unsigned most significant bit first, with exactly the agreed width. Zero bits means no symbol and no wait. A missing nonempty symbol is a HOLD. Reject out-of-range ranks, wrong widths, unknown observations and impossible combinations. Look up the sole target from known, ranks and selected K values. Recheck the binding before reading, transmitting, retaining and releasing. Separate authenticated framing and trusted evidence are required. A bit string alone proves nothing. Writes MUST independently check the live fence atomically with the effect. This profile grants no write authority.

## Claims

Optimality covers only the declared finite possibilities, fixed menu, static subsets, tuple codes and cost order. Report protocol setup, framing, mandatory durable history, planning, lookup, local checks, retries and model use separately. Zero C means no additional decision payload under the agreement. Total zero communication additionally requires no external observation, synchronization, invocation, acknowledgement or other exchange for the decision. Zero K means no selected probe. No claim of zero machine work follows.

## Local execution

This optional part of tantu/2026-12-30 applies to pure reads. Participants MUST explicitly agree to use it for the same immutable model and execution rules. A matching calendar date alone is insufficient. Without that agreement the local execution extension is unavailable. A pure read requires no file proposal. This extension adds no fields to the model, proposal or receipt.

The host MUST bind the actor, observer, purpose, authorized scope, authority epoch, validity interval, model and selected plan to the requested action and its inputs. It MUST establish coverage, origin, availability and permission for each observation. It MUST check that the operation is a pure read and determine whether independent evaluation is required. An absent, conflicting, expired or ambiguous binding requires HOLD.

A read returns the protected effect and permitted reply of the selected action, including its reason. Any required refusal is part of that outcome. HOLD means the host cannot establish a safe answer. It MUST NOT infer a negative answer from missing evidence or silence.

## Local evidence

A host MAY evaluate the selected observations at their authorized location. When a request refers to stored state, the host MUST identify the exact immutable observation, its content, the authorized selection and any significant ordering or multiplicity. A reference or digest alone provides no authority. A caller cannot declare that an input has already been checked.

Revalidate the binding before reading, transmitting, retaining and releasing. A change of identity or content inside a pinned read, a revoked grant, an impossible selection or an uncertain check MUST stop that read. A host MAY begin a new read under a new valid agreement. It MUST NOT silently switch evidence within a read.

## Execution choices

Direct evaluation computes the target from the selected plan. It is available only when all required facts and checks are available. A host MAY use a deterministic local operation in place of a model invocation if it establishes the same target and no independent judgment is required.

Verified reuse starts with a previously established result. The host MUST prove that the result is valid for the current binding and all relevant dependencies. It MUST establish equality of the protected effect and permitted reply, including the reason. Equal visible text or a sample of matching executions is insufficient. A conclusive miss permits fresh evaluation under a still valid binding. An inconclusive check requires HOLD.

Batch sharing permits the host to use a completed pure read again without repeating its derivation or equivalence check. The host MUST recognize the same immutable observation and binding within one live batch. It MUST exclude independent evaluations. It MUST preserve each required response, its position and its association with the request. An unfinished, failed or uncertain evaluation cannot supply a result. Discard the sharing relation at the end of the batch.

When independent evaluation is required, the host MUST obtain that evaluation separately or HOLD. Cost cannot make an ineligible route eligible. Before releasing a batch, the host MUST confirm that its evidence and authority still hold. An invalidated read cannot release a stale result.

## Retention and effects

Equality for one read permits no inference about future equivalence. A keeper MAY merge histories only under the future equivalence of the declared model and within the authorized retention boundary. Mandatory audit history, approvals, receipts and recovery obligations remain in force.

To create or replace files, use the separate tantu/2026-12-28 agreement. Preserve its exact bytes, ordered checks, approval, replay and atomic commit requirements. No local result grants a write. No implementation may infer an upgrade or translate an identifier in place.

## Cost and conformance

Implementation guidance. Let D be the cost of a fresh evaluation, V the cost of checking a prior result and h the probability of a conclusive hit. If every miss leads to the same fresh evaluation, checking costs V + (1 - h) D in expectation. Checking is cheaper when V is less than h times D. Measure using a single agreed unit and include evidence access. This estimate cannot change the selected facts or override HOLD.

Compare each admissible route with the protected reference result on the same inputs. Test a valid hit, a conclusive miss, a changed grant, a replaced snapshot, an independent review, a duplicate read and a repeat in a later batch. Report communication, retention, local work, retries, model use and time separately.

Zero decision bits means no symbol is needed for the agreed observation. A zero communication claim additionally requires that no external lookup, call, synchronization, acknowledgement or other exchange is necessary for that decision. A local read can still consume memory and processing time.

## Action rule

Implementation guidance for a bound pure read. Express an action in one sentence.

Given this view, return the outcome shared by every remaining possibility. If they disagree, obtain an authorized distinction or hold. Keep what can still change a later outcome.

First validate the agreement, scope and evidence. An empty set of possibilities requires HOLD. Compare the complete effect and permitted reply, including the reason. Different observers can receive different permitted replies. Their protected effects must agree with the same reference transition for the same actual state and action. Agreement on visible text alone cannot establish this.

A compiler can group states by the validated view and test each group before execution. A uniform group needs no further fact to determine the outcome. A mixed group needs an eligible plan that distinguishes conflicting outcomes. If no such plan exists, hold. This analysis does not permit omitting a selected symbol, changing the fixed plan from a hidden state, bypassing independent review or releasing a result after invalidation.

For example, let a read report whether a revision matches. Access is known. When access is denied, both revisions yield the same refusal. With access granted, one bit distinguishes match from mismatch. A keeper that must answer after a later grant without reacquiring the revision must preserve that distinction even while access is denied, if authorized. If retention is prohibited and the fact cannot be reacquired, hold when it is needed.

This is a local decision rule. A concurrent write still requires an atomic check at the store. A missing reply still leaves a possible prior effect. Reconcile it before retrying. No vote, new envelope or extra round trip is implied.

## Concurrent actions

A decision describes one view. Two decisions that are correct in isolation can conflict when both take effect. This section defines an optional claim of order independence for a bounded group of actions. It adds no message, field or authority. It does not require a host to order unrelated work.

The host MUST fix the group, unique operation identities, allowed starting states, protected constraints, reference transitions and permitted interference. It MUST establish a nonempty set of possibilities and coverage of every actor and dependency that can change the result. Include partial completion, retries, recovery and changes in authority. A repeated delivery of one operation MUST NOT count as a new operation. An unbounded or unknown source of interference prevents the claim unless a verified boundary excludes it.

For each possible starting state, consider every permitted order and every prefix, including a run that stops after any subset. Every prefix MUST preserve the constraints. Each action MUST produce the same protected effect and permitted reply, including its reason, as promised for that action at the start. After the same subset has completed from the same start, all reachable states MUST agree on every permitted future observation under the model. Required history and audit obligations still apply. Checking only pairs or only final replies is insufficient.

The host MUST also establish that actual executions implement these transitions, including atomic visibility and recovery. A proof about sequential orders alone cannot exclude lost updates. A host MAY use a proof instead of enumeration. Before and through the effect it MUST keep the proof assumptions valid, including scope and authority. An earlier check, a cached result or a historical receipt cannot protect a mutable condition.

If the claim fails, the host MUST NOT rely on an independent decision for the affected effect. It MAY protect the shared condition with an atomic conditional operation, serialize conflicting work and evaluate again, or reserve disjoint rights under a verified bound. A reservation must exclude double use and account for recovery. If the host cannot establish a safe outcome it MUST HOLD. A failed condition or lost reply does not identify the cause. Resolve any possible prior effect before retrying.

For example, three workers each hold a copy. Any two may retire their copies while one remains. Allowing all three to proceed on those observations can remove the last copy. A store can instead test for a remaining copy and perform each retirement in one indivisible operation. A rejected retirement has a different outcome, so this fallback does not establish order independence. Report coordination and retries separately from the existing communication, memory and probe costs.
