# Tantu 2026-12-28 · File update checks

Use Python 3.9 or later in this directory. All examples are synthetic. The files need no network or installation. Run only trusted local readers.

```sh
python3 check.py
python3 carriers.py
```

The first command verifies the example binding and prepares the stream. It tests no reader by default. The second renders example MCP and A2A envelopes and identifies the HTTP body. The HTTP document is the original proposal.json file, including any trailing JSON whitespace.

## Test a local reader

```sh
python3 check.py -- python3 your_reader.py
```

The program after the separator runs locally with your privileges and a 120-second timeout. It reads raw LF-delimited local frames on stdin and writes one compact JSON object containing only verdict and reason per input to stdout. Log to stderr. A mismatch exits nonzero. Alternatively, export and compare in separate steps.

```sh
python3 check.py --emit > frames.bin
python3 check.py --answers > expected.jsonl
python3 check.py --compare actual.jsonl
```

Supply actual.jsonl from your own reader. Avoid text-mode pipes or redirectors that rewrite bytes. The final record ends in CR without LF. Some records deliberately contain invalid UTF-8 or invalid JSON. Record numbers are one-based. Rows 1 through 17 correspond to decisions.json. Then come 18,432 generated combinations and 11 boundary cases. Each boundary case resets the baseline to compact JSON of proposal and now from decisions.json, in file order. Replace the first occurrence, pad to the specified total byte size with spaces, or use raw base64 bytes as directed. Add the indicated hexadecimal prefix or suffix last.

## Limits

Schema files check shape only. They cannot establish decoded name uniqueness after parsing, exact numbers after rounding, trusted evidence or host behavior. Receipt files illustrate one local storage shape. Nothing in this kit authorizes or applies a change.

- [Specification](https://tantuprotocol.org/specification/)
- [Test instructions](https://tantuprotocol.org/checks/)
- [Host checks](https://tantuprotocol.org/host-tests/)
