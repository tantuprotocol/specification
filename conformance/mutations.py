# SPDX-License-Identifier: Apache-2.0
"""A killed mutant must finish normally and produce an incorrect answer."""
import json
from pathlib import Path
import runpy
import subprocess
import tempfile

here = Path(__file__).resolve().parent
source = (here / 'planner.mjs').read_text()
harness = runpy.run_path(str(here / 'check.py'))
trials = [
    ('priority', 'const priorities = [...order]', "const priorities = [...'CMK']", 'choice/MKC'),
    ('lookahead', 'last[s]', '0', 'later/future'),
    ('permissions', 'known, target, ...columns.map(c => c.values)', 'known, target', 'policy/unused'),
    ('rank width', 'Math.ceil', 'Math.floor', 'rank/three'),
    ('zero width', "padStart(w, '0') : null", "padStart(w, '0') : '0'", 'zero/0'),
    ('probe sum', 'a + c.cost', 'Math.max(a, c.cost)', 'rank/additive-K'),
    ('identity', 'const blocks = quotient(rows)', 'const blocks = rows.map((_, i) => i)', 'group/equivalent'),
    ('prefix safety', '!allowed.has(s)', '!allowed.has(start)', 'group/prefix'),
    ('independent review', 'if (!independent && complete.has(id))', 'if (complete.has(id))', 'batch/order-2'),
    ('stale authority', 'v => v === true', 'v => true', 'batch/revoked-3')
]
wanted = {x[-1] for x in trials}
cases = {q['id']: q for q in harness['cases']() if q['id'] in wanted}
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / 'planner.mjs'
    for label, old, new, name in trials:
        if source.count(old) != 1:
            raise ValueError('mutation no longer applies: ' + label)
        q = cases[name]
        expected = harness['encode'](dict(id=name, result=harness['solve'](q))) + b'\n'
        path.write_text(source.replace(old, new))
        actual = subprocess.run(['node', str(path)], input=harness['encode'](q) + b'\n',
                                stdout=subprocess.PIPE, check=True, timeout=15).stdout
        if json.loads(actual)['id'] != name:
            raise ValueError('invalid mutant output')
        try:
            harness['compare'](expected, actual)
        except ValueError:
            print(label, 'detected by', name)
        else:
            raise ValueError('undetected mutation: ' + label)
