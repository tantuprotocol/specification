# MCP, A2A and HTTP

Generate [complete messages](checks.md) offline from the same proposal to try each one.

## MCP tool result

In this example, the parties negotiate MCP `2025-11-25`. After initialization and tool discovery, the client calls a read-only tool with a scoped reference.

```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "fetch_proposal",
    "arguments": { "ref": "r1" }
  }
}
```

The server resolves `r1` against the authenticated association. It returns the original proposal bytes as standard base64 in `result.structuredContent.proposalBase64` and an equivalent serialized text block. Use one agreed representation. Reject conflicting copies. Decode once and validate the recovered bytes before consulting local state.

The JSON-RPC ID correlates a response. Changing it leaves the scoped Tantu operation unchanged. If an [MCP resource](https://modelcontextprotocol.io/specification/2025-11-25/server/resources) supplies staged files, pin the exact revision and verify all bytes independently. A change notification can prompt a refresh. It cannot prove that the last update arrived.

See the [MCP tools](https://modelcontextprotocol.io/specification/2025-11-25/server/tools).

## A2A message and artifact

The A2A 1.0 example sends the proposal in one raw part. For an agent producing an update, use the same part shape in a task artifact. The string shown below is a placeholder for the complete base64 value.

```json
{
  "message": {
    "messageId": "m1",
    "role": "ROLE_USER",
    "parts": [
      { "raw": "<base64>", "mediaType": "application/json" }
    ]
  }
}
```

Send this body to the selected agent's `/message:send` endpoint with `A2A-Version: 1.0` and `Content-Type: application/a2a+json`. In a task response, select the agreed artifact ID and revision. Wait for all parts before decoding. The example uses one complete part, rejects ambiguous selections and never infers a file commit from a completed task.

See the [A2A specification](https://a2a-protocol.org/latest/specification/).

## HTTP document

A private review endpoint can accept the original proposal directly. This example reads a trusted fixture from the test kit and prepares a request body locally.

```python
from pathlib import Path

body = Path("proposal.json").read_bytes()
headers = {"Content-Type": "application/json"}
```

In this mapping, `POST /review` with a `204` response acknowledges receipt for review. It reports no file effect. A missing reply leads to [reconciliation](recovery.md) using the original scoped request. An [If-Match precondition](https://www.rfc-editor.org/rfc/rfc9110.html#section-13.1.1) on one file protects only the selected representation.

## Keep the receiver independent

- Carry only the [proposal](schema.md). Reject a local test frame at the receiving endpoint.
- Reject malformed carrier data and bound its size before decoding. Base64 preserves bytes. It adds no secrecy or authority. Check duplicate decoded keys and exact numbers on the recovered JSON before ordinary parsing can lose them.
- Obtain the output files separately. Resolve a local snapshot or immutable object version using a host-owned mapping. Do not fetch an arbitrary URL or open a supplied path. Keep credentials and signed URLs out of artifacts and logs.
- Apply the [line limit](encoding.md) only when using line framing. A raw document can contain formatting line feeds. Bound raw document resources separately.
