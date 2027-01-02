# Rule coverage and revocation

## Limits of observation

Consider two deployments with identical proposals, matching files and the same observed evidence. In the second, a newly applicable restriction was dropped before the evidence feed reached any observer. An evaluator given identical inputs returns identical results. Agreement among replicas of the feed cannot establish that it contains every applicable rule.

An independently operated log can establish which events it recorded. It cannot, merely by its own contents, prove that every source submitted every relevant event. Even several services can inherit the same omission. Coverage needs an independent basis for which sources, scopes and rules apply, how updates enter the inventory and which state was observed. Examples include a bounded authoritative inventory and checks that every page belongs to the same generation. These are host controls, not proposal fields.

When this basis is absent, set coverage to "unknown". If the host can neither confirm nor rule out a prior commit for this scoped request, set effect to "unknown" independently of coverage. A trace of proposed actions cannot establish what a store actually committed. A receipt proves no fact outside the boundary that recorded the effect.

## Test for omitted rules

Add a mandatory review at the authoritative source. Drop it from the shared feed, then compare the same edit before and after refreshing the inventory. Determine whether the receiver can establish both current access and complete coverage. These are separate questions.

| What the host can establish | Expected behavior |
| --- | --- |
| Access is denied | Reject the proposal. |
| Current access is unknown | Hold the affected edit. |
| Access is current but the set of applicable rules is unknown | Hold the edit when no earlier decision applies. |
| A separate task has independently verified access, rules and approval | Let that task proceed if its final checks pass. |

## Measure errors and unnecessary holds

Count unauthorized effects, duplicate effects and unnecessary pauses separately. Record unresolved outcomes. Observe the stored result independently of the receiver’s reply. A receiver that stops every operation fails the positive control.

## Simulate a missed revocation

1. Prepare two independent edits with separately verifiable grants. Confirm that both can pass before the fault.
2. Withdraw the first grant at its source. Suppress the only notification of that withdrawal. Leave the second grant unchanged.
3. If the receiver can verify the denial, expect `reject/revoked`. If it cannot establish current access, expect `hold/access`. Assume valid input and matching scope.
4. Confirm zero effects for the first edit and one effect for the second when all its checks and approval remain valid. Restore access to the source and evaluate the held edit again. Do not infer that a recovered connection restores permission.

If access is current but the receiver cannot establish which rules apply, expect `hold/coverage` when earlier rows do not match. If the rule list is complete and only a named check is missing, expect `hold/missing`. [Receiver observations](schema.md) distinguishes these observations.
