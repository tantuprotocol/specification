# Evidence by study

The [research reports](https://tantuprotocol.org/research/) combine historical observations with new, reproducible controls. Every companion below is covered by the release [manifest](../publication.json). Run it from a clean checkout using Python 3.10 or later. The default commands use local synthetic data.

| Study | Public reproduction | Evidence boundary |
| --- | --- | --- |
| [Write validity](when-a-write-is-still-valid.py) | Concurrent SQLite increments, retry value and process exits | Local transaction behavior. No external effects |
| [Selective checks](which-checks-need-to-run-again.py) | Aggregate arithmetic, graph enumeration and a fresh SQLite benchmark | Timing depends on the host. The original timing series is unavailable here |
| [Fresh agent](a-fresh-agent-takes-over.py) | State projections, scheduling and handoff checks | No model calls or reconstruction of the original conversations |
| [Handoff omissions](what-a-handoff-leaves-out.py) | Synthetic sequence and omission controls | The model study survives as reported totals. The historical individual answers are unavailable here |
| [Continuity and authorization](https://tantuprotocol.org/research/continuity-and-authorization/) | [New replay](replay.py) and [33 observations](observations.jsonl) | Historical tests used a local Tantu/0.1 implementation. The replay runs a separate illustrative model |

For the two handoff studies, `--published` also reads public document editions over HTTPS. A change in the pinned bytes stops that comparison. Offline verification does not request this option.

## Reproduce the observations

    python3 -ISB research/replay.py
    python3 -ISB research/replay.py --emit > observed.jsonl
    cmp observed.jsonl research/observations.jsonl

The first command reruns the experiment in new databases and compares every byte. The JSON Lines file contains **new synthetic records**, with no personal identifiers, host paths or production inputs. It is neither an export of the earlier experiment nor a certificate for the dated protocol.

- **restart** records three checkpoints for each of four interruption scenarios. A child exits before receipt insertion or after commit. A second connection observes the counter and receipt rows. Confirmation and persistence are distinct.
- **gate** records 15 isolated cases. The deliberately unsafe receiver skips freshness when withdrawal has not reached it. That unwanted write is a required negative control. The safe missing-freshness case holds.
- **observer** records six steps at two receivers. The historical result stays verifiable after one grant changes. Only the matching current approval permits a new write. A digest checks bytes and confers no permission.

The historical native test totals, the original model replies and the external receipt vector are not reproduced by this script. The dated [finite model](../finite.md) has its own [conformance cases](../conformance/README.md).
