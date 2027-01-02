# File reader tests

[Download the offline kit](wire/tantu-wire-2026-12-28.zip) · [SHA-256](wire/tantu-wire-2026-12-28.zip.sha256)

Check the ZIP digest, extract the folder and run `python3 -ISB verify.py` with Python 3.9 or later. No installation or network connection is required.

The kit reproduces the 611-byte binding for `tantu/2026-12-28` and compares all 18,460 replies from a separate reader with the expected verdicts and reasons. This local comparison covers synthetic inputs. It does not certify a third-party deployment or a live host.

## Schemas and test cases

- Schemas · [Proposal](wire/proposal.schema.json), [frame](wire/frame.schema.json), [receipt](wire/receipt.schema.json)
- Examples · [Proposal](wire/proposal.json), [output bytes](wire/output-bytes.hex.json), [receipt](wire/receipt.example.json)
- Test cases · [17 decisions](wire/decisions.json), [byte boundaries](wire/boundaries.json)
- Programs · [check.py](wire/check.py), [carriers.py](wire/carriers.py)
- Reference · [Specification](wire/specification.md), [test guide](wire/README.md), [checksums](wire/SHA256SUMS.txt)

## Run the tests locally

For fixture checks alone, open the wire folder in the kit or save the eight JSON files and two Python programs above together. Review the programs and run the following command there with Python 3.9 or later. The programs use the standard library and synthetic data.

```sh
python3 check.py
```

The default run reproduces the 611-byte binding input, checks the example receipt, detects two altered proposals and prepares 18,460 test records. It exercises the fixtures alone. To test your reader, connect it explicitly.

## Compare reader outputs

Replace `your_reader.py` with a trusted local program. The command after `--` runs with your account's privileges.

```sh
python3 check.py -- python3 your_reader.py
```

Read binary stdin and emit one JSON object per record on stdout with exactly `verdict` and `reason`. Send diagnostics to stderr. The runner reports the first mismatch by line and [decision row](decisions.md). Each input is a **local frame**, never a proposal to apply.

For another language or a separate test environment, export a byte stream. Preserve invalid UTF-8, CR and the final record without LF. Text conversion can invalidate this test.

```sh
python3 check.py --emit > frames.bin
python3 check.py --answers > expected.jsonl
```

Run your reader on `frames.bin` and save its output as `actual.jsonl`. Compare it with the following command.

```sh
python3 check.py --compare actual.jsonl
```

## Test coverage

| Group | Records | Purpose |
| --- | --- | --- |
| [Decision examples](wire/decisions.json) | 17 | One direct case per ordered result. |
| Overlapping conditions | 18,432 | Generate combinations of structural, access, effect, dependency and head conditions. Some inputs exercise the same result. |
| [Byte boundaries](wire/boundaries.json) | 11 | Exercise decoded duplicate names, malformed bytes, exact decimals, length limits and recovery at end of input. |

The runner selects the first active condition by construction. It contains no general-purpose proposal evaluator. Passing the stream does not exercise a receiving endpoint, independent observation, permission checks or atomic application.

## Generate example messages

```sh
python3 carriers.py
```

The command prints an MCP request and result, an A2A request and artifact, and the HTTP body length and digest. All three examples recover the original `proposal.json` bytes locally. The HTTP body is that file itself. No requests leave the machine. See [transport mappings](bindings.md).

## Check a host separately

Verify durable results through a separate reader. Test interruption and concurrency in the [host checks](host-tests.md). Include the input version, operating environment, observed effects and untested conditions when you [report a result](conformance.md).
