# File handoffs

A producer prepares one edit. The receiver decides whether it still applies. Only the host can publish it.

## A single proposal for two files

In [edit-1](wire/proposal.json), replacing a page and creating its preview form a single operation. The producer stages both outputs and passes their shared binding to the receiver.

## Receiver responsibilities

The receiver reconstructs the proposed change using the staged bytes and checks the destination independently. If a new review is mandatory, follow the [coverage rules](schema.md).

## Recovery after a lost reply

Follow [the same request through a timeout](recovery.md). The caller and the store can have different information about whether the edit took effect.

## Implementation paths

| If you are building | Start with |
| --- | --- |
| A producer that stages files | [Reproduce the binding](quickstart.md) from both outputs. |
| A reader that evaluates proposals | Separate the [two inputs](readers.md) and check the [decision order](decisions.md). |
| A host that changes files | [Protect the commit](apply.md) and test a [missing notification](testing.md). |
| An adapter for another protocol | [Map the identifiers](interop.md) and test how a retry behaves. |
