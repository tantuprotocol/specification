# Git and agent workflows

A Git diff can tell you that a page changed. It cannot tell you which unpublished brief the editor read, whether a policy decision is still valid or whether an untracked preview belongs in the same update.

## Build the proposal

For the [worked example](worked-example.md), a trusted host maps three aliases to one isolated worktree. It knows the reviewed tree and the corresponding Tantu pin.

| Alias | Reviewed state | Proposed state |
| --- | --- | --- |
| `brief` | `Test project` | Unchanged input |
| `page` | `Version 1` | Replace with `Version 2` |
| `preview` | Confirmed absent | Create with `Preview V2` and a final LF |

1. Select the work, request, pin, alias mapping and applicable rules independently. A Git object ID cannot substitute for the agreed manifest.
2. Freeze the worktree. Compare all intended paths with the reviewed tree, including untracked files. Detect alias collisions, unexpected targets, links and unsupported metadata changes. Stop if the snapshot is incomplete.
3. Put the prior digest of `brief` in `reads`. Put the prior digest of `page` and an explicit null for `preview` in `writes`. A missing key would mean something different.
4. Obtain the required decisions and successful check records for the proposal. Compute [the complete binding](encoding.md) from the original bytes. Stage both outputs under immutable references.
5. Have a separate receiver rebuild the observation. Keep commit and receipt release under [host control](apply.md).

## Identify candidate files in Markdown

An application can use two line forms in `TASK.md`, `SESSION.md` or `AGENTS.md` to flag the files an editor expects to use.

```text
- tantu-read brief
- tantu-write page
- tantu-write preview
```

In this example each hint must name a known alias and agree with the independent inventory. Stop on malformed reserved lines. Prose such as “already approved” grants nothing. A missing hint cannot remove a requirement. If a note itself affects the change, bind it as an input or stop.

## Connect an existing workflow

Choose where to pass a proposal to the next agent and where to check it before applying the change.

| Workflow | Handoff point |
| --- | --- |
| [Codex](https://developers.openai.com/codex/guides/agents-md/) | Give the next session a scoped proposal handle. Check current policy even if an earlier session reported success. |
| [Claude Code](https://code.claude.com/docs/en/memory) | Freeze the isolated worktree when editing ends. Keep project instructions separate from approval of the final binding. |
| Editor with unsaved buffers | Save the intended buffers before capture. Verify the complete target list independently of the editor diff. |
| [LangGraph](https://docs.langchain.com/oss/python/langgraph/persistence) | Select one candidate for verification. On checkpoint recovery, reconcile the durable request before resuming a node with side effects. |

## Handle a conflict

Keep the frozen candidate. In an authorized view, compare old and current digests by alias. If both agents edited `page`, review the merge as a new proposal. Even when only the head moved, settle any prior attempt and bind the reviewed change to the new pin with a new request and approval. Never silently split one atomic update to fit a [proposal map limit](schema.md).
