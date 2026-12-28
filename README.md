# Tantu

Tantu is a protocol for verifying proposed file updates across agent handoffs. It defines the ticket exchanged between participants, the checks a receiver performs and the conditions a host must enforce before applying an update.

**Status** · Editor’s draft 0.1 · Wire identifier `tantu/0.1`

[Read the specification](specification.md) · [Quickstart](https://tantuprotocol.org/quickstart/) · [Try a handoff](https://tantuprotocol.org/examples/) · [Conformance](https://tantuprotocol.org/conformance/)

## The same proposal can have different outcomes

An agent prepares a revised page and a new preview. A second agent receives the ticket. Assume the other checks pass.

| Current observation | Local result | Host behavior |
| --- | --- | --- |
| Access was revoked | `reject/revoked` | Do not apply the update or disclose a receipt. |
| The earlier attempt has an unknown outcome | `hold/effect` | Reconcile the earlier attempt before retrying. |
| The same change already committed | `replay/committed` | Check the candidate and disclosure rights before returning a receipt. Never write again. |
| All checks pass and the reviewed version is current | `ready/current` | Verify separate approval and protect the checks through commit. |

A ticket identifies a proposal. It cannot grant permission. When conditions overlap, apply the [ordered decision table](https://tantuprotocol.org/specification/#section-7) from the first row.

## Implement a reader

1. Validate the original bytes of the [sample ticket](https://tantuprotocol.org/wire/ticket.json). The [ticket schema](https://tantuprotocol.org/wire/ticket.schema.json) covers structure. Check duplicate names and exact numbers before a lossy conversion.
2. Decode the [proposed bytes](https://tantuprotocol.org/wire/output-bytes.hex.json) and reproduce the 604-byte binding in section 10.3.
3. Run all [17 synthetic cases](examples.md). Only the ticket crosses the handoff. Obtain current evidence locally.
4. Describe the version, role, transport and failure cases you tested. A reader result alone says nothing about atomic writes or crash recovery.

## Participate

[Open a specification issue](https://github.com/tantuprotocol/specification/issues) with the section number, a synthetic input and the two interpretations you want to compare. See [how to contribute](CONTRIBUTING.md) for proposed changes and security boundaries.

This draft has no standards body endorsement. No open-source license has been selected for this repository.
