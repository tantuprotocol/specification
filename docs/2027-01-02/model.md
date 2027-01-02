# Model and agreement

SILT LLC · [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0)

This specification defines decisions between already bound observers. A receiver needs a distinction exactly when two possibilities that it cannot separate require different protected outcomes. A keeper needs the distinction if any permitted future action sequence can reveal it. A probe is dispensable if the remaining observations still separate every required pair.

## Shared assumptions

Both ends MUST explicitly agree on tantu/2026-12-30, the exact immutable model, actor, purpose, observer, authority epoch, freshness window and cost order. Absence, ambiguity, expiry, conflict or a changed binding MUST stop execution (HOLD). A HOLD is a local refusal, never an inferred negative answer. A prior receipt, silence or cached agreement cannot confer live authority. No implicit upgrade, downgrade or reinterpretation of a tantu/2026-12-28 record is allowed. A host using tantu/2026-12-28 MUST preserve its exact bytes, reason, ordering, replay and commit rules. Independent review obligations survive optimization.

## State and observation model

The local interchange value is a closed record {profile, rows, known, allow, columns, goal, order}. Arrays are ordered, dense and zero based. Scalar codes are integers 0..65535. Reject unknown fields. rows contains 1..1024 states and 1..16 actions per state, rectangular and total. Each cell [next, effect, reply] identifies a state and codes for the entire protected effect and permitted reply including any observable reason. Use explicit refusal transitions for prohibited actions. goal is an action index for a read decision or the string future for the trusted keeper. known and allow each contain one code per state. known is the receiver's already validated view. Equal allow codes forbid further distinction by optional observations and output. known MUST respect allow.

At most 12 columns are offered. Each is {kind, values, cost} with one code per state. kind C denotes a one-way sender observation, M a retained observation and K a pure local probe. Cost is zero for C and M and a positive integer code for K. Each column MUST be realizable at its declared location, independently authorized, current and constant within each allow class. The host MUST certify coverage, provenance and availability before planning. No table may use a hidden live state identifier as a receiver input. order is a permutation of CMK expressed as three letters.

## Conditions for action

Implementation guidance for a bound pure read. Express an action in one sentence.

Given this view, return the outcome shared by every remaining possibility. If they disagree, obtain an authorized distinction or hold. Keep what can still change a later outcome.

First validate the agreement, scope and evidence. An empty set of possibilities requires HOLD. Compare the complete effect and permitted reply, including the reason. Different observers can receive different permitted replies. Their protected effects must agree with the same reference transition for the same actual state and action. Agreement on visible text alone cannot establish this.

A compiler can group states by the validated view and test each group before execution. A uniform group needs no further fact to determine the outcome. A mixed group needs an eligible plan that distinguishes conflicting outcomes. If no such plan exists, hold. This analysis does not permit omitting a selected symbol, changing the fixed plan from a hidden state, bypassing independent review or releasing a result after invalidation.

For example, let a read report whether a revision matches. Access is known. When access is denied, both revisions yield the same refusal. With access granted, one bit distinguishes match from mismatch. A keeper that must answer after a later grant without reacquiring the revision must preserve that distinction even while access is denied, if authorized. If retention is prohibited and the fact cannot be reacquired, hold when it is needed.

This is a local decision rule. A concurrent write still requires an atomic check at the store. A missing reply still leaves a possible prior effect. Reconcile it before retrying. No vote, new envelope or extra round trip is implied.

## Profile identifiers

Set `profile` to `tantu/2026-12-30` for this model. A required refusal is an answer under the agreement. HOLD means the host lacks a safe answer. A file reader uses separate [verdict and reason fields](decisions.md).
