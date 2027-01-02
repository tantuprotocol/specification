# What is Tantu?

Tantu is an open protocol for maintaining continuity and consistent action across independent agents, even when they have different knowledge, operate in different environments, or resume work at different times.

An editor asks an agent to publish a page and its preview together. The connection drops just after the agent sends the request. The editor opens a different assistant and says, “Finish publishing.”

The new agent can read the draft. It can even see the finished page. But did this particular request publish it? Did someone else make the same edit? Has the editor changed the brief since then?

## One request, three possible outcomes

Give the second agent the original request and access to the evidence it is allowed to check. The right next step depends on what the receiving system can establish.

- **The update committed.** Verify the original change and current access. Return the recorded result without writing again.
- **The update is still unresolved.** Wait for the store to settle the earlier attempt. A timeout alone says nothing about whether the write happened.
- **No write occurred and the brief changed.** Stop. The preview was prepared against an earlier input, so publishing it could undo the editor’s intent.

[Run this handoff in Python](handoff.md). The example works offline and uses two local processes.

## What stays consistent?

**Continuity** means a later agent can identify the same operation and find out what happened to it. A conversation summary can describe the plan. The receiving system supplies the evidence of the effect.

**Consistency** means agents can rely on the same rules for the same action and current facts. They may see different details. A reviewer might see a permitted status while an editor sees the full receipt. Both must agree on whether the page changed.

## When to use Tantu

Use Tantu when you build a tool that agents can retry, a service that accepts changes from other agents, or a workflow that moves between sessions. For example, a build agent can check whether review evidence still applies after a dependency changes. Two maintenance agents can test whether deleting their own replicas would leave a recoverable copy.

A single read with no later consequences may need only a normal tool call. Tantu becomes useful when a later decision depends on what was checked, what changed or what another operation could still do.

## How to get started

Follow the [architecture](architecture.md) to see who is responsible for each check. The [core concepts](concepts.md) explain how much information an agent needs. If your system already uses MCP or A2A, see [how the protocols fit together](protocols.md).

## Implement and contribute

Implement a [file reader](readers.md) to decide whether a proposed edit still applies. For a bounded decision with several possible information sources, start with the [four-state example](finite-example.md). Each path has its own tests and agreement.

A useful [contribution](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/CONTRIBUTING.md) can be as small as two cases that look identical to an agent but require different outcomes. Include the agreed inputs, the expected result and the observation that separates them.

SILT LLC publishes the specifications, code and tests under [Apache 2.0](https://www.apache.org/licenses/LICENSE-2.0) and the guides and white paper under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See the [license scope](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/LICENSE-SCOPE.md) and [governance](https://github.com/tantuprotocol/specification/blob/docs-2027-01-02-r1/GOVERNANCE.md).
