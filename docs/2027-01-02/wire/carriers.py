"""Render fixture envelopes without opening a connection."""
import json
import base64
from pathlib import Path
from hashlib import sha256

def examples(proposal):
    encoded = base64.b64encode(proposal).decode("ascii")
    payload = {"proposalBase64": encoded}
    part = {"raw": encoded, "mediaType": "application/json"}
    rpc = {"jsonrpc": "2.0", "id": 3}
    return {
        "mcpRequest": dict(rpc, method="tools/call", params={
            "name": "fetch_proposal", "arguments": {"ref": "r1"}}),
        "mcpResponse": dict(rpc, result={"structuredContent": payload, "content": [
            {"type": "text", "text": json.dumps(payload, separators=(",", ":"))}]}),
        "a2aRequest": {"message": {
            "messageId": "m1", "role": "ROLE_USER", "parts": [part]}},
        "a2aArtifact": {"artifactId": "a1", "parts": [part]},
        "httpBody": {"file": "proposal.json", "length": len(proposal),
                     "sha256": sha256(proposal).hexdigest()}
    }

def main():
    path = Path(__file__).resolve().parent
    data = (path / "proposal.json").read_bytes()
    text = json.dumps(examples(data), indent=2)
    parsed = json.loads(text)
    result = parsed["mcpResponse"]["result"]
    copies = [result["structuredContent"]["proposalBase64"],
              json.loads(result["content"][0]["text"])["proposalBase64"],
              parsed["a2aRequest"]["message"]["parts"][0]["raw"],
              parsed["a2aArtifact"]["parts"][0]["raw"]]
    body = (path / parsed["httpBody"]["file"]).read_bytes()
    if body != data or any(base64.b64decode(x, validate=True) != data for x in copies):
        raise SystemExit("Fixture round trip failed")
    print(text)

if __name__ == "__main__":
    main()
