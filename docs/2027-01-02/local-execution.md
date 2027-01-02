# Local execution

## Conditions for local reads

This optional part of tantu/2026-12-30 applies to pure reads. Participants MUST explicitly agree to use it for the same immutable model and execution rules. A matching calendar date alone is insufficient. Without that agreement the local execution extension is unavailable. A pure read requires no file proposal. This extension adds no fields to the model, proposal or receipt.

The host MUST bind the actor, observer, purpose, authorized scope, authority epoch, validity interval, model and selected plan to the requested action and its inputs. It MUST establish coverage, origin, availability and permission for each observation. It MUST check that the operation is a pure read and determine whether independent evaluation is required. An absent, conflicting, expired or ambiguous binding requires HOLD.

A read returns the protected effect and permitted reply of the selected action, including its reason. Any required refusal is part of that outcome. HOLD means the host cannot establish a safe answer. It MUST NOT infer a negative answer from missing evidence or silence.

## Evidence at the source

A host MAY evaluate the selected observations at their authorized location. When a request refers to stored state, the host MUST identify the exact immutable observation, its content, the authorized selection and any significant ordering or multiplicity. A reference or digest alone provides no authority. A caller cannot declare that an input has already been checked.

Revalidate the binding before reading, transmitting, retaining and releasing. A change of identity or content inside a pinned read, a revoked grant, an impossible selection or an uncertain check MUST stop that read. A host MAY begin a new read under a new valid agreement. It MUST NOT silently switch evidence within a read.

## Recomputation, verification and reuse

Direct evaluation computes the target from the selected plan. It is available only when all required facts and checks are available. A host MAY use a deterministic local operation in place of a model invocation if it establishes the same target and no independent judgment is required.

Verified reuse starts with a previously established result. The host MUST prove that the result is valid for the current binding and all relevant dependencies. It MUST establish equality of the protected effect and permitted reply, including the reason. Equal visible text or a sample of matching executions is insufficient. A conclusive miss permits fresh evaluation under a still valid binding. An inconclusive check requires HOLD.

Batch sharing permits the host to use a completed pure read again without repeating its derivation or equivalence check. The host MUST recognize the same immutable observation and binding within one live batch. It MUST exclude independent evaluations. It MUST preserve each required response, its position and its association with the request. An unfinished, failed or uncertain evaluation cannot supply a result. Discard the sharing relation at the end of the batch.

When independent evaluation is required, the host MUST obtain that evaluation separately or HOLD. Cost cannot make an ineligible route eligible. Before releasing a batch, the host MUST confirm that its evidence and authority still hold. An invalidated read cannot release a stale result.

## Retention requirements

Equality for one read permits no inference about future equivalence. A keeper MAY merge histories only under the future equivalence of the declared model and within the authorized retention boundary. Mandatory audit history, approvals, receipts and recovery obligations remain in force.

To create or replace files, use the separate tantu/2026-12-28 agreement. Preserve its exact bytes, ordered checks, approval, replay and atomic commit requirements. No local result grants a write. No implementation may infer an upgrade or translate an identifier in place.
