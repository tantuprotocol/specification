# Verification history

## 2027-01-02 · Documentation headings, revision 2

The [reading edition](docs/2027-01-02/README.md) now uses short section names for concepts and verbs for instructions. Earlier web links still reach the same sections. The protocol texts, wire examples, Quickstart program and test inputs are unchanged.

The [previous offline edition](https://github.com/tantuprotocol/specification/releases/tag/docs-2027-01-02-r1) remains available.

## 2027-01-02 · Offline documentation, revision 1

[Read the archived edition](docs/2027-01-02/README.md) or download the [documentation ZIP](docs/tantu-docs-2027-01-02.zip?raw=true). The archive includes the 36 chapters, Quickstart and original file reader kit. Compare its [checksum](docs/tantu-docs-2027-01-02.zip.sha256) with the release notes. The [manifest](docs/2027-01-02/manifest.json) records the two protocol identifiers and individual digests.

The original [documentation tag](https://github.com/tantuprotocol/specification/releases/tag/docs-2027-01-02) remains available. Neither protocol changed.

## 2027-01-02 · Documentation

The [new guide](https://tantuprotocol.org/docs/2027-01-02/) follows one publishing request across a lost reply, a changed brief and a withdrawn grant. The [offline quickstart](https://tantuprotocol.org/docs/2027-01-02/handoff/) runs two local agent processes against SQLite. The [edition index](https://tantuprotocol.org/versions.json) lists the example digest under `documentation.editions`.

The documentation date is independent of the protocol identifier. The [earlier documentation](https://tantuprotocol.org/docs/2026-12-30/) and [verification release](https://github.com/tantuprotocol/specification/releases/tag/verification-20270102-8faf4ef) remain available.

## 2027-01-02 · Finite decisions and evidence

The protocol identifiers remain `tantu/2026-12-30` and `tantu/2026-12-28`. This publication changes verification and documentation only.

- Added [6,486 finite cases](conformance/README.md), an independent JavaScript planner, a Python oracle and ten implementation mutations.
- Added a [study index](research/README.md), four existing public companions and 33 fresh synthetic SQLite observations.
- Added the single-command verifier, a read-only CI job and digest coverage for the new files.

The [previous snapshot](https://github.com/tantuprotocol/specification/tree/7229dd32ad7154cfb196cb1dd717eef29e047ad8) contains the name-only author credit and the offline kit. Its 18,460 file records and 16 executable examples retain their original scopes.

## Pin a publication

Read the full commit and the expected SHA-256 of `publication.json` from [versions.json](https://tantuprotocol.org/versions.json) under `verification`. Use a separately retained commit and digest when repeating an older run. The branch and a human-readable release tag are for discovery. The commit and the retained digest identify the exact snapshot.

    git checkout --detach COMMIT
    git rev-parse HEAD
    sha256sum publication.json
    python3 -ISB verify.py

Replace COMMIT with the 40-character commit ID. Compare both values before running code. A checksum alone cannot authenticate its publisher. The [verification runs](https://github.com/tantuprotocol/specification/actions/workflows/verify.yml) list the commits tested.
