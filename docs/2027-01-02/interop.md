# Interoperability

## Relationship to other work

The agent dialog requirements in [USECASES](references.md) address resumption, cross-hop correlation and action-specific approval. [HANDOFF](references.md) describes offers, status replies and handling of uncertain outcomes. A valid dialog or signed status can help identify the intended operation. The applying host still needs the current dependencies of the proposed bytes.

[CHECKPOINT](references.md) already describes reconciling earlier effects and rechecking approvals. [FENCING](references.md) considers invalidation of dependent results at release time. This document specifies one bounded binding and decision procedure for file updates. It does not require a particular checkpoint or dialog protocol.

A proposal can accompany an existing task or checkpoint. The examples show which identifiers travel with a task and which checks the receiving application performs.

See [carrier examples](bindings.md) or prepare a [proposal from Git](workflows.md).

## Handoffs and tasks

| Existing mechanism | What to keep | What to check separately |
| --- | --- | --- |
| [OpenCheckpoint](https://opencheckpoint.org/specification/) | Work context, operation history, preconditions and stop conditions | Bind the exact output and verify permission when the write happens. |
| [MCP Tasks](https://modelcontextprotocol.io/extensions/tasks/overview) | Task identifier, polling and result retrieval | Resolve the result to the reviewed change before applying it. |
| [A2A](https://a2a-protocol.org/latest/topics/life-of-a-task/) | Context, tasks and artifacts | Verify the intended artifact revision and destination policy. |
| [Agent Client Protocol](https://agentclientprotocol.com/protocol/session-setup) | Session loading when supported by the agent | Check grants again before continuing a pending edit. |
| [IETF agentproto](https://datatracker.ietf.org/wg/agentproto/about/) | Dialog correlation and lifecycle | Preserve the mapping to individual outstanding operations. |

## Trace one operation across protocols

Assume one task produces two candidate edits. Keep the task identifier for routing. Assign each proposed change its own request identifier in the agreed work scope. A task completing successfully does not establish that either proposal committed.

For an MCP tool result or an A2A artifact, an application can carry an opaque reference to the original proposal. The recipient resolves it within its own authorized scope. It obtains the staged bytes separately. Never treat a serialized object that has already lost duplicate names or number precision as the original proposal.

To test this mapping, send a proposal, lose the reply and replay the same request through the adapter. Check the [durable effect count](apply.md) independently.

## State and evidence

| Mechanism | Question it helps answer |
| --- | --- |
| [HTTP If-Match](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) | Does the current representation still match its validator? |
| [W3C PROV](https://www.w3.org/TR/prov-dm/) | Which activities, agents and entities contributed to this output? |
| [LangGraph persistence](https://docs.langchain.com/oss/python/langgraph/persistence) | Which state belongs to this thread at a checkpoint? |
| [Temporal replay](https://docs.temporal.io/workflow-execution) | How can a workflow recover progress from recorded events? |

## When existing mechanisms suffice

A host may already bind the exact candidate to an operation, preserve its receipts, and enforce the current rules inside a transaction. In that case, test those controls first. Use a proposal when two implementations need to identify the same change across that boundary.

A useful comparison holds the proposed bytes constant, changes the grant immediately before commit and counts actual writes. Repeat after a dropped acknowledgment. See the [delayed reply](late-replies.md).
