# Tantu and other protocols

A publishing application can use MCP to reach a tool, A2A to delegate work and Tantu to decide whether a proposed action still applies. Each can also be used independently.

## MCP connects an application to tools and data

An [MCP](https://modelcontextprotocol.io/docs/2026-07-28/getting-started/intro) server might expose a tool for staging a preview and a resource for reading the current brief. Its client can discover those capabilities and invoke the tool. If the connection closes before the response arrives, the client needs a way to resolve the effect of the call.

## A2A coordinates work between agents

With [Agent2Agent](https://a2a-protocol.org/latest/topics/what-is-a2a/), an editor can delegate a task to a publishing agent, follow its status and receive an artifact. A task can cover several file operations. Keep the [task lifecycle](https://a2a-protocol.org/latest/topics/life-of-a-task/) distinct from the commit history of each operation.

## Tantu checks the action

Suppose the publishing agent used a tool that committed the page, then disconnected before it could report success. A second agent takes over the task. It needs to decide what happened to the write, even if the task still appears to be in progress.

Keep the original Tantu work and request together with the proposed change. Obtain current evidence from the receiving side. A new tool call can ask about the same operation. A matching authorized receipt resolves that operation without repeating the write.

## Connecting the three

For this example, the application associates an A2A task with `docs` and `edit-1`. The tool accepts a reference to the staged outputs. The receiving host checks the binding, verifies current access and protects the effect.

This is one possible application design. The protocols do not automatically share identities, approval or storage guarantees. See [identifier mappings](bindings.md) before choosing how to carry a proposal.
