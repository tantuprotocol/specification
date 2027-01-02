# Concurrent actions

## Order independence

A decision describes one view. Two decisions that are correct in isolation can conflict when both take effect. This section defines an optional claim of order independence for a bounded group of actions. It adds no message, field or authority. It does not require a host to order unrelated work.

The host MUST fix the group, unique operation identities, allowed starting states, protected constraints, reference transitions and permitted interference. It MUST establish a nonempty set of possibilities and coverage of every actor and dependency that can change the result. Include partial completion, retries, recovery and changes in authority. A repeated delivery of one operation MUST NOT count as a new operation. An unbounded or unknown source of interference prevents the claim unless a verified boundary excludes it.

For each possible starting state, consider every permitted order and every prefix, including a run that stops after any subset. Every prefix MUST preserve the constraints. Each action MUST produce the same protected effect and permitted reply, including its reason, as promised for that action at the start. After the same subset has completed from the same start, all reachable states MUST agree on every permitted future observation under the model. Required history and audit obligations still apply. Checking only pairs or only final replies is insufficient.

The host MUST also establish that actual executions implement these transitions, including atomic visibility and recovery. A proof about sequential orders alone cannot exclude lost updates. A host MAY use a proof instead of enumeration. Before and through the effect it MUST keep the proof assumptions valid, including scope and authority. An earlier check, a cached result or a historical receipt cannot protect a mutable condition.

If the claim fails, the host MUST NOT rely on an independent decision for the affected effect. It MAY protect the shared condition with an atomic conditional operation, serialize conflicting work and evaluate again, or reserve disjoint rights under a verified bound. A reservation must exclude double use and account for recovery. If the host cannot establish a safe outcome it MUST HOLD. A failed condition or lost reply does not identify the cause. Resolve any possible prior effect before retrying.

For example, three workers each hold a copy. Any two may retire their copies while one remains. Allowing all three to proceed on those observations can remove the last copy. A store can instead test for a remaining copy and perform each retirement in one indivisible operation. A rejected retirement has a different outcome, so this fallback does not establish order independence. Report coordination and retries separately from the existing communication, memory and probe costs.

## Group verification

Run the [execution checks](finite-checks.md) and record the first failing subset. A store that serializes the operations may prevent loss even though their outcomes depend on order.
