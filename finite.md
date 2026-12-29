# 2026-12-29 · Finite decisions

This specification defines decisions between already bound observers. A receiver needs a distinction exactly when two possibilities that it cannot separate require different protected outcomes. A keeper needs the distinction if any permitted future action sequence can reveal it. A probe is dispensable if the remaining observations still separate every required pair.

## Agreement

Both ends MUST explicitly agree on tantu/2026-12-29, the exact immutable model, actor, purpose, observer, authority epoch, freshness window and cost order. Absence, ambiguity, expiry, conflict or a changed binding MUST stop execution (HOLD). A HOLD is a local refusal, never an inferred negative answer. A prior receipt, silence or cached agreement cannot confer live authority. No implicit upgrade, downgrade or reinterpretation of a tantu/2026-12-28 record is allowed. A host using tantu/2026-12-28 MUST preserve its exact bytes, reason, ordering, replay and commit rules. Independent review obligations survive optimization.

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