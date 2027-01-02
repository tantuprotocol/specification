# File binding example

Follow the two output files through the proposal, binding and observation. Run the [Python example](quickstart.md) to compare your result.

## Input and output bytes

This example uses work "docs", request "edit-1", revision 1 and version "build-1". Let H(s) mean the lowercase hexadecimal SHA-256 digest of the exact UTF-8 bytes of s. Quotation marks below delimit strings and do not enter the input. LF is one octet 0x0A. Concatenation is denoted by +. No other file has a line ending in this example.

```text
prior brief         "Test project"
prior page          "Version 1"
prior preview       confirmed absent
decision policy     "rule v1"
check editorial     "style v1 pass"
output page         "Version 2"
output preview      "Preview V2" + LF
```

The short evidence records are opaque fixture strings. They exercise encoding alone. In this example the manifest digest input is the concatenation below, using the ASCII hexadecimal text returned by H. This particular manifest construction is only a fixture convention.

```text
"brief=" + H("Test project") + LF + "page=" + H("Version 1") + LF
```

## Complete proposal

The proposal below is sufficient to reproduce the binding using the two output byte strings above. The preview is deliberately listed before the page in writes.

```json
{
 "spec": "tantu/2026-12-28",
 "work": "docs",
 "request": "edit-1",
 "base": {
  "revision": 1,
  "version": "build-1",
  "manifest":
"26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369"
 },
 "reads": {
  "brief":
"fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030"
 },
 "writes": {
  "preview": null,
  "page":
"543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b"
 },
 "decisions": {
  "policy":
"e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
 },
 "checks": {
  "editorial":
"2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
 },
 "change":
"f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b"
}
```

## Exact binding input

Remove display space, tabs, CR and LF from the following array. None occurs inside a string in this array. This gives exactly 611 octets, without a trailing LF. In particular, page sorts before preview in both target maps.

```json
["tantu/2026-12-28","docs","edit-1",[1,"build-1",
"26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369"
],
[["brief",
"fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030"
]],
[["page",
"543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b"
],["preview",null]],
[["policy",
"e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
]],
[["editorial",
"2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
]],
[["page",
"d77d967596b5ca3588ce4945f9bc99872303102e4bd8eebe96bd3341dd166f35"
],["preview",
"928532328bbefa708f9b92e3439ce10a24da3ac6f7ea851fc193c913c2adb94d"
]]]
```

The resulting change digest is the following single string shown without quotation marks.

```text
f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b
```

## Local test observation

Use the following object as now and the proposal above as proposal in the local frame. The observation assumes an authorized editor, a complete inventory and no earlier effect. The candidate is computed from the two output files.

```json
{
 "work": "docs",
 "head": {
  "revision": 1,
  "version": "build-1",
  "manifest":
"26111c30fef6150b3bcef311109e54f6c3815315f0ef732e6847f985a38b3369"
 },
 "access": "granted",
 "coverage": "complete",
 "effect": "none",
 "record": null,
 "candidate":
"f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b",
 "assets": {
  "page":
"543de70dd7c72c338861ff25d4946a6654963da108d4e2878e47c3a284eb3d9b",
  "brief":
"fecbeddb7197fcbb42af9ec5af087e7c324258017a56a5db47cde9c3a8810030",
  "preview": null
 },
 "decisions": {
  "policy":
"e164d0ede92b2f0ef546dbba2cae28e2ee8bcb825b3420bd13c846849b0a850f"
 },
 "checks": {
  "editorial":
"2b2248df014cad1c68918ab4f4bddd02741c5314d0f7b8113f5788393bcb6b06"
 }
}
```

The result is ready/current. With only the value of now.decisions.policy replaced by H("rule v2"), the result is hold/decision. If instead a newly applicable restriction is missing from the original proposal, set now.coverage to "unknown" and obtain hold/coverage. Restore the original observation before each comparison.
