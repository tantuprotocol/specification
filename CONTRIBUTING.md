# Reviewing Tantu

Start with a [specification issue](https://github.com/tantuprotocol/specification/issues). Use synthetic data only. Keep credentials, customer files, private messages and exploitable deployment details out of public reports.

## Report an ambiguity

- Identify the protocol date, section, role and transport.
- Give the smallest input for which two interpretations disagree.
- State the expected local result, permitted file changes and receipt disclosure separately.
- Include the behavior of each implementation you tested, with its version.

## Versioning

Use a unique ISO calendar date (`YYYY-MM-DD`) for every version. Its sole identifier is `tantu/` followed by that date. Keep operation names in the specification. Do not accept aliases or append profile names. Add the date to the version history and machine-readable index, publish the corresponding text and verify matching schemas, examples, bindings, receipts and checksums. Preserve the original meaning of each recorded operation.

## Propose a change

Quote the affected rule and suggest replacement text. Include a counterexample, a compatibility analysis and a reproducible example. A change to the binding, decision order or permissible effects needs a new wire identifier and migration examples.

An issue records a proposal. Only a revision to the published specification changes a requirement. See [governance](https://github.com/tantuprotocol/specification/blob/main/GOVERNANCE.md) for review and appeals.

## Submit a pull request

1. Link the issue, identify the files and their [license scope](https://github.com/tantuprotocol/specification/blob/main/LICENSE-SCOPE.md), and describe how to reproduce the result. Keep technical changes separate from editorial corrections.
2. Submit only work you have the right to license. Identify third-party sources and preserve notices. Flag known [patent concerns](https://github.com/tantuprotocol/specification/blob/main/PATENTS.md). You retain copyright in your work.
3. By intentionally submitting a contribution for inclusion you offer it under Apache-2.0 for normative text, code, schemas, examples and tests, and CC BY 4.0 for original explanatory text and illustrations. Explicitly confirm the applicable grants in the pull request. For Apache-2.0 contributions, certify the [Developer Certificate of Origin 1.1](https://developercertificate.org/) for each commit with `git commit -s`. Check the public name and email in your sign-off first. A sign-off records your certification and does not transfer ownership.
4. Run `python3 -I -B execution_checks.py` for behavior changes. Include the versions, expected outcome, actual result and counterexample. Use only synthetic inputs. Maintainers regenerate the publication manifest and check the distributed files with `python3 -I -B verify_publication.py` before release.

Follow the [code of conduct](https://github.com/tantuprotocol/specification/blob/main/CODE_OF_CONDUCT.md). Use the [private reporting procedure](https://github.com/tantuprotocol/specification/blob/main/SECURITY.md) for vulnerabilities.
