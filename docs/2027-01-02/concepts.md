# Core concepts

Which facts could change the next action? Start with two possible histories. In one, the editor’s request committed. In the other, the host never received it. Both end with the same empty inbox. An agent that sees only the inbox cannot safely choose between them.

## Communication

Ask for the distinction that changes the answer. For a permitted status check, an authorized lookup may settle whether `edit-1` committed. Sending the whole draft again would not resolve that question.

If the receiver already has enough validated facts to answer a pure read, the agreed plan can require zero additional decision bits. Establishing the agreement, checking freshness and delivering a reply can still cost work.

## Memory

Keep distinctions that matter later. Two page versions can contain identical text but have different operation histories. A reader displaying the page may treat them alike. An agent deciding whether to repeat the write needs the operation record.

The [finite model](model.md) makes this precise. States can share a memory class only if every permitted future sequence leads to the same observable outcomes. Mandatory audit records still have to survive.

## Computation

A host can recompute a result, verify a previous one or share a completed pure read within a live batch. Suppose a review depends on the brief and the draft. A change to an unrelated image might leave the review valid. A change to the brief requires fresh evidence. A required independent review still needs its own evaluation.

These choices interact. Keeping a verified result can save computation, while checking it may take more communication than recomputing locally. The [observation plan](observations.md) compares the available choices in an agreed priority order.

## Coordination

Three agents each manage one of three copies. Each sees two other copies and proposes deleting its own. Any pair of deletions leaves a copy. All three together destroy the last one.

Check the whole group, including what can happen after any partial completion. If an allowed order can violate the constraint, the host can serialize the deletions and check again before each effect. The [concurrency rule](coordination.md) also checks the effect and reply promised to each participant.

## Choose the applicable rules

Use `tantu/2026-12-30` for [finite decisions](finite-example.md) under an agreed model. Use `tantu/2026-12-28` for [file updates](introduction.md). A finite read can help decide what to inspect. Only the host can authorize and commit a write.

The date in the documentation menu identifies the guide you are reading. The [version history](evolution.md) records which agreement each operation uses.
