# Tantu documentation · 2027-01-02

Start with [What is Tantu?](index.md) or [run the handoff](handoff.md). The first five chapters follow one publishing request. All 36 chapters are available locally. Links to external standards, other releases and online services are optional.

## Verify the download

Check the ZIP SHA-256 against the value in the release notes before running code. Extract the directory, open it in a terminal and use Python 3.10 or later with SQLite. No package installation or account is needed.

```sh
python3 -ISB verify.py
```

The verifier checks [the inventory](manifest.json), local links, the printed commands and all three outcomes. To check an externally recorded manifest digest, append `--manifest-sha256` and that digest. The two agents run as local processes with synthetic data.

On Linux with user namespaces, util-linux, bubblewrap, libseccomp and /usr/bin/python3, run `python3 -ISB isolate.py` to deny network access, mount the inputs read-only and repeat the checks with only `handoff.py` present. The isolation command stops if these controls are unavailable.

## Reading order

1. [What is Tantu?](index.md)
2. [Architecture](architecture.md)
3. [Core concepts](concepts.md)
4. [Tantu and other protocols](protocols.md)
5. [Quickstart](handoff.md)
6. [Four-state quickstart](finite-example.md)
7. [Model and agreement](model.md)
8. [Observation selection](observations.md)
9. [Local execution](local-execution.md)
10. [Concurrent actions](coordination.md)
11. [Finite decision checks](finite-checks.md)
12. [File handoffs](introduction.md)
13. [File update quickstart](quickstart.md)
14. [File update scope](specification.md)
15. [Proposals and observations](schema.md)
16. [Encoding and binding](encoding.md)
17. [Decision order](decisions.md)
18. [Commit and retry rules](apply.md)
19. [Receipts and retries](receipts.md)
20. [Handoff recovery](recovery.md)
21. [Delayed replies](late-replies.md)
22. [File reader](readers.md)
23. [Evidence and approval](evidence.md)
24. [Security and privacy](security.md)
25. [Interoperability](interop.md)
26. [MCP, A2A and HTTP](bindings.md)
27. [Git and agent workflows](workflows.md)
28. [Try a handoff](examples.md)
29. [File binding example](worked-example.md)
30. [File update conformance](conformance.md)
31. [File reader tests](checks.md)
32. [Rule coverage and revocation](testing.md)
33. [Host conformance tests](host-tests.md)
34. [References](references.md)
35. [Tantu white paper](whitepaper.md)
36. [Version history and proposals](evolution.md)

## Agreements and credits

[Finite decisions](resources/finite.md) use `tantu/2026-12-30`. [File updates](wire/specification.md) use `tantu/2026-12-28`. The [file reader kit](wire/tantu-wire-2026-12-28.zip) includes its own offline tests. This edition is identified by `docs-2027-01-02-r2`.

Ailin Sun · SILT LLC. [Apache-2.0](LICENSE) covers code, normative text, examples and machine-readable data. [CC BY 4.0](LICENSE-DOCS) covers original explanations, illustrations and the white paper. See [NOTICE](NOTICE). Internal links have been adapted for local reading. Third-party materials retain their own terms.
