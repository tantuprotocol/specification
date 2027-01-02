# SPDX-License-Identifier: Apache-2.0
"""Run the same portable checks locally and on CI. Requires Python 3.10+ and Node 22+."""
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parent


def check(path, cwd=ROOT):
    print('Checking', path, flush=True)
    subprocess.run([sys.executable, '-ISB', str(path)], cwd=cwd, timeout=240, check=True)


if __name__ == '__main__':
    check('verify_publication.py')
    check('verify.py', ROOT / 'docs' / json.loads((ROOT / 'publication.json').read_bytes())['guide']['date'])
    check('execution_checks.py')
    check('conformance/check.py')
    check('conformance/mutations.py')
    check('research/replay.py')
    for companion in ('a-fresh-agent-takes-over', 'what-a-handoff-leaves-out',
                      'when-a-write-is-still-valid', 'which-checks-need-to-run-again'):
        check('research/' + companion + '.py')
    kit = ROOT / 'wire/tantu-wire-2026-12-28.zip'
    with tempfile.TemporaryDirectory() as tmp:
        with zipfile.ZipFile(kit) as z:
            z.extractall(tmp)
        path = Path(tmp) / kit.stem
        check('verify.py', path)
        check('test_integrity.py', path)
    print('Verified the documentation archive, finite suite, research replays and file-update kit.')
