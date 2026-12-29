# Reviewing Tantu

Start with a [specification issue](https://github.com/tantuprotocol/specification/issues). Use synthetic data only. Keep credentials, customer files, private messages and exploitable deployment details out of public reports.

## Report an ambiguity

- Identify the protocol date, section, role and transport.
- Give the smallest input for which two interpretations disagree.
- State the expected local result, permitted file changes and receipt disclosure separately.
- Include the behavior of each implementation you tested, with its version.

## Versioning

Use a unique ISO calendar date (`YYYY-MM-DD`) for every version. Its sole identifier is `tantu/` followed by that date. Keep operation names in the specification. Do not accept aliases or append profile names. Add the date to the version history and machine-readable index, publish the corresponding text and verify matching schemas, examples, bindings, receipts and checksums. Preserve the original meaning of each recorded operation.

## Propose a change

Quote the affected rule and suggest replacement text. Include a counterexample, a compatibility analysis and a reproducible example. A change to the binding, decision order or permissible effects needs a new wire identifier and migration examples.

An issue records a proposal. Only a revision to the published specification changes a requirement. The project is accepting feedback through issues while licensing and contribution terms are under review. Please defer code contributions.
