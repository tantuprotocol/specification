# Architecture

A handoff joins an agent’s proposed action to facts controlled by the system that can carry it out. The following roles describe responsibilities. A single application can perform more than one role.

```mermaid
flowchart TD
  A["Agent A"] -->|Proposal| B["Receiver B"]
  S["State and evidence"] -->|Current facts| B
  B -->|Verdict| H["Host"]
  H -->|Atomic commit| S
  H -->|Authorized result| B
```

## Who knows what?

**Agent A** is the producer. It prepares a new page and its preview. It names the work and the request, records the version it read and binds the proposed change to the exact output bytes and dependencies. The bytes can travel separately.

**Agent B** is the receiver. It takes over the same request. It obtains the staged files and checks them against the proposal. It asks the receiving system for current facts, including the status of any earlier attempt. It cannot certify those facts by copying Agent A’s notes.

**The host** controls the operation. It authenticates the actor, checks authority and approval, and protects the write. It commits the files, the new version and the receipt together. It can also refuse an operation that passed the receiver’s checks.

## Where the evidence lives

The store holds versioned state and a durable record indexed by the work and request. A policy service may hold the editor’s current grant. A review system may hold evidence about the exact draft. A digest lets the receiver compare bytes. The host still has to establish where the evidence came from and whether it applies now.

The [proposal](schema.md) crosses the handoff. The receiving side builds its own observation from these sources. A local evaluation produces a verdict and a reason. The host separately decides what result it may disclose to this recipient.

## From request to receipt

1. Agent A stages the page and preview under request `edit-1`.
2. The receiver reconstructs the change from both files. It checks the current brief, review evidence, destination and prior effect.
3. If the verdict is `ready/current`, the host repeats the checks inside the boundary that protects the write. It needs current permission and independent approval for the exact operation.
4. The host commits once, reads back the result and returns the permitted receipt. A dropped connection can interrupt this last step after the files are durable.

## What survives a restart?

Agent B uses the same work and request to resolve the outcome. If the receipt matches, the host checks the submitted bytes and both current permissions before releasing the historical result. A receipt for version 2 can still be valid after another editor has published version 3.

If the host cannot rule out an earlier writer, it must wait or reconcile. For the details, follow [recovery after a lost reply](recovery.md) and the [commit boundary](apply.md).
