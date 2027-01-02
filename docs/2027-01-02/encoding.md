# Encoding and binding

## Original octets

Decode one UTF-8 JSON text as in [RFC8259](references.md). Reject a byte order mark, an ill-formed encoding, a malformed JSON value, extra non-whitespace data or a duplicate decoded member name in any object. For example, "work" and "w\u006frk" are the same member name. A decoder that overwrites duplicate keys without exposing them cannot validate the original input. Check before converting to a native map.

All stated members are required. Reject additional members in fixed objects, unsupported versions and values of the wrong type. No strings, booleans or nulls are converted to numbers. Interpret a number using its exact mathematical value before checking the integer range. For a revision, 0.1e1 is valid and denotes 1. The value 1.00000000000000001 is invalid even on a host where floating-point conversion rounds it to 1.

To bound the work of checking a very long exponent, compare decimal digit counts before expanding a power of ten. A nonzero significand and the available number of trailing zeroes bound the possible scale of any valid revision. Floating-point approximation is unnecessary.

Ignore leading zeroes when measuring the magnitude of an exponent. The length of a significand or exponent alone does not determine whether a revision is valid.

## Line transport

When using a stream of line records, split on LF (0x0A) alone. The stream adapter consumes the LF. A single-record line API receives the bytes of exactly one record without an LF, and rejects an LF anywhere in those bytes, even as trailing JSON whitespace. In contrast, the stream adapter reads a trailing LF as the end of that record. A final nonempty record at end of input is valid without LF. A terminating LF does not introduce a further empty record. A blank line does represent an invalid record.

Exclude the LF and at most one immediately trailing CR (0x0D) from a record's length. This same CR rule applies at end of input. Reject records longer than 131072 octets after that exclusion. Perform the CR exclusion only once. An adapter passing a record to the single-record line API preserves any trailing CR for that API. Thus, if a valid record padded with spaces occupies exactly 131072 octets, appending one CR is permitted and appending two is not. Other CR octets count toward the limit. They are JSON whitespace outside strings. An unescaped control character inside a string is invalid.

The line length limit covers the entire line record, including both members of a local test frame. It does not impose a limit on other transports. Never truncate a map to make a record fit.

On an empty, malformed or overlong record, return one reject/invalid result for that record. Discard only the remainder of the offending record, including its terminating LF if present. If that LF was already consumed, resume immediately. A reader can do this while buffering at most the limit plus a possible final CR. Producers should emit compact records followed by LF. [Multi-line examples](worked-example.md) display one JSON value each. Remove display whitespace before sending a line.

## Identifiers, digests and pins

**Identifier**  
A case-sensitive string of 1 to 96 ASCII characters. The first is a letter or digit. The rest are letters, digits, period, underscore or hyphen. This also applies to the keys of all alias maps. Compare decoded strings exactly, without case folding or locale transformations.

**Digest**  
A string of 64 lowercase hexadecimal characters. Compute SHA-256 as specified in [RFC6234](references.md) on the indicated octets. Encode every octet of the result with its high nibble first, using the alphabet 0123456789abcdef. Preserve leading zeroes.

**Pin**  
An object containing exactly "revision", "version" and "manifest". The revision is an integer in the inclusive range 1 to 2147483647. The version is an identifier. The manifest is a digest. The work scope defines the manifest bytes. Equality requires all three values to be equal.

**Map**  
A JSON object from distinct alias identifiers to digests. Only where explicitly stated can a value be null. A missing member and an explicit null have different meanings. Map ordering in the input is insignificant.

Both ends must use the same alias definitions and evidence encoding. The host must refuse unresolved aliases, distinct asset aliases resolving to the same asset, and any attempt to turn a supplied identifier into an uncontrolled path. A label is scoped to its map. Resolve assets in the same namespace for both input and target checks.

## Binding the proposed contents

The producer and receiver use the same calculation. The receiver must obtain the exact output bytes it intends to apply. A claimed output digest is insufficient.

The host sets now.candidate when constructing the observation. A local evaluator uses the supplied value and does not require staged files. If the staged output aliases differ from the keys of writes, or any output bytes are unavailable, the host has no complete candidate. Set now.candidate to null. Never hash a subset or a superset, even if the resulting digest would match the proposal. Apply [Ordered evaluation](decisions.md) in order. A local replay result cannot authorize disclosure without the complete matching outputs.

1. Construct a temporary map called outputs by digesting the bytes of each proposed file. The key set must equal that of writes. Missing or additional targets cannot be silently ignored. This map is not a proposal member.
2. For each map, pairs(map) is an array of two-element arrays. The first element is a key and the second is its value, including any null. Sort pairs by increasing ASCII key bytes, shorter prefix first. An empty map yields [].
3. Form the following array, substituting the actual values. Take the revision, version and manifest from base, even if the current head differs.

```text
[spec, work, request, [revision, version, manifest],
 pairs(reads), pairs(writes), pairs(decisions), pairs(checks),
 pairs(outputs)]
```

Serialize this array as UTF-8 JSON with no whitespace between tokens, no string escapes, and no trailing newline. All strings in this array use an alphabet that can be written without escapes. Serialize the revision in ordinary decimal integer notation without a sign, leading zeroes, fraction or exponent. Hash the resulting octets once to get change.

Neither change itself nor the host's approval enters this array. The request identifier does enter it. A second request for the same file bytes therefore has a distinct binding input. The original JSON spelling, property order, and transport delimiter do not enter the binding.

## Check a mismatch

Compare the [611-byte example](quickstart.md) at three points. First compare the bytes after hex decoding. Then compare the ordered pairs, including the null precondition for `preview`. Finally compare the compact array against the [exact binding input](worked-example.md) before hashing it.

For the [test proposal](wire/proposal.json) and [output bytes](wire/output-bytes.hex.json), the expected change is `f18f71198aa870d1dfcd3e4b1b4525818577e3b830e9f80cca3ff89ef55e2f4b`.
