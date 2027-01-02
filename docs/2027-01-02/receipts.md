# Receipts and retries

For the example change, updating two files is **one effect**. The host commits both files, their successor pin and a durable record together. A sequence of independent renames can expose the first file while the second is still pending.

## Reserve an operation key

Use `(work, request)` as the durable uniqueness key within the authority for that work. Allocate it before dispatch and preserve it across retries, sessions and restarts. Associate each pending attempt with its authenticated route and exact change.

| Observation under protection | Host behavior |
| --- | --- |
| No effect and no unresolved writer outside the protection | Reevaluate all conditions. Consider publication only with current approval. |
| Matching committed change | Return a historical outcome only after the disclosure checks. No second write. |
| Different change under a committed key | Reject conflicting reuse. Preserve the original record. |
| Outcome uncertain | Reconcile the original operation. Keep publication blocked for that ambiguity. |

These are host actions. The [decision order](decisions.md) checks structure, scope and access before history.

## Inspect a durable record

The [example record](wire/receipt.example.json) uses the [reproducible example](worked-example.md) files. The [local JSON Schema](wire/receipt.schema.json) checks its shape. It defines no new wire message. Verify storage integrity, recompute every digest and check the transition independently.

| Field | Meaning |
| --- | --- |
| `work` and `request` | The original scoped operation. |
| `change` | The complete reviewed binding. |
| `prior` and `successor` | The state immediately before and after the atomic effect. |
| `outputs` | A digest for each installed target, including the final line feed in `preview`. |

Read back the committed version through an independent reader. A later edit can move the head. Check the recorded successor at its own version. To reconstruct a sequence, resolve a prior pin to the preceding protected record. A matching pair of pins alone cannot authenticate the history.

## Release a receipt

At release, enforce [the disclosure conditions](apply.md) for the intended recipient. Use [the privacy test](security.md) to check what the response reveals.

## Set retention limits

Set retention according to the time that retries, restored backups and outstanding workers can remain active. Expire access independently. Before removing detail, preserve enough durable state to prevent a consumed key from becoming available again. A minimal marker can block a new write without establishing the original result.

If cleanup or restore makes a previous effect unknowable, retain `effect: "unknown"`. Reconcile pending writers and history before accepting work in the affected range. Rotating a session or waiting out a timeout cannot free an ambiguous key.

## Separate audit from telemetry

A protected audit store can link the applying identity, authority generation, approval reference, timestamp and output aliases to a record. Keep these details out of routine traces. An [OpenTelemetry log](https://opentelemetry.io/docs/specs/otel/logs/data-model/) can carry a random diagnostic ID and an internal processing phase. Restrict access and avoid tokens, paths, proposal digests and history-dependent messages in caller-visible logs.
