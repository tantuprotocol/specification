# Security and privacy

## Privacy Considerations

Even a content-free alias may link a user across services. A digest of a predictable document or decision can reveal its contents through guessing. Keep credentials, personal history and unnecessary context out of proposals. Prefer short-lived, scoped aliases and protect both the transfer and any stored copies. Expire access separately from retaining the minimum record needed to reconcile retries.

A reason such as revoked, decision or committed can reveal the existence of a person, policy or earlier action. Keep detailed outcomes inside the authorized boundary. Limit external responses and diagnostics accordingly.

## Security Considerations

A digest binds content. It neither authenticates the producer nor proves the truth or freshness of evidence. Require authenticated associations, integrity protection, and trusted resolution of staged bytes. Reject ambiguous mappings and prevent target substitution between resolution and use. Treat all inputs as data, including strings that resemble object properties or filesystem names.

Bound decoder work, including nesting and numeric conversion. A parser must preserve required distinctions among missing, null, false and zero. A schema applied after lossy parsing cannot detect overwritten fields or rounded numbers.

The If-Match precondition in Section 13.1.1 of [RFC9110](references.md) can guard a selected representation. A validator for a file alone does not necessarily cover a separate policy. Repeating a read before a write still leaves a race when the two are uncoordinated. Do not claim atomic behavior for a store that can commit the files and lose the record, or for an external grant outside its protection.

Use the fail-closed treatment in [Retries and disclosure](apply.md) for an uncertain retry. Protect the operation store against rollback and reassignment of old identifiers. A restored backup can predate the effect under investigation.

## Test what an unauthorized caller can learn

Create two histories that differ only in whether a protected receipt exists. Send the same unauthorized request to both. Use the [response comparison](apply.md) and repeat with [five changes to the submitted evidence](host-tests.md).

Check [freshness and approval](evidence.md) and protect [receipt disclosure](receipts.md).
