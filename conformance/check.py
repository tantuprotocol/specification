# SPDX-License-Identifier: Apache-2.0
"""Emit deterministic records or compare a separate implementation to the oracle."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
cases = runpy.run_path(str(HERE / 'cases.py'))['cases']
solve = runpy.run_path(str(HERE / 'oracle.py'))['solve']


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def unique(items):
    require(len(items) == len(dict(items)), 'duplicate field')
    return dict(items)


def anchors(results):
    # These expectations come directly from hand-worked examples.
    for order, choice in [('CMK', 4), ('MKC', 1), ('CKM', 2)]:
        plan = results['choice/' + order]
        require(plan['mask'] == choice and plan['frontier'] == [
            [1, 1, 0, 0], [2, 0, 1, 0], [4, 0, 0, 1]], 'priority ' + order)
    require(results['choice/CMK']['target'] == [[0, 0], [0, 1], [0, 1], [0, 0]], 'four-state read')
    require(results['zero/0'] == [0, 0] and results['zero/1'] == 'HOLD', 'zero width')
    require(results['choice/future']['target'] == [0, 1, 2, 3], 'keeper')
    require(results['later/future']['target'] == list(range(33)), 'deep refinement')
    require(results['rank/mask-tie']['mask'] == 1, 'mask tie')
    require(results['rank/additive-K']['frontier'] == [[3, 0, 0, 131070]], 'probe sum')
    require(results["decode/bits-'01'"] == [1, 0], 'rank order')
    require(results['policy/uniform']['mask'] == 0, 'uniform')
    require(results['batch/order-0']['evaluated'] == ['a'], 'sharing')
    require(results['batch/order-1']['evaluated'] == ['a', 'a'], 'batch boundary')
    for i in range(1, 7):
        require(results['group/copies-' + str(i)] == 'PASS', 'proper subset')
    require(results['group/equivalent'] == 'PASS', 'future, not state equality')
    for name in ['choice/no-source', 'policy/known', 'policy/unused', 'policy/target',
                 "decode/bits-'11'", 'group/duplicate', 'group/future', 'group/prefix',
                 'group/copies-7', 'group/multiple-starts', 'batch/proof-2-0']:
        require(results[name] == 'HOLD', name)
    for name, value in results.items():
        if name.startswith(('invalid/', 'agreement/', 'batch/revoked-')):
            require(value == 'HOLD', name)


def corpus():
    inputs, answers, groups, results = bytearray(), bytearray(), Counter(), {}
    for q in cases():
        name = q['id']
        require(name not in results, 'duplicate input ' + name)
        inputs.extend(encode(q) + b'\n')
        result = solve(q)
        results[name] = result
        groups[q['op']] += 1
        answers.extend(encode(dict(id=name, result=result)) + b'\n')
    anchors(results)
    report = dict(records=len(results), by_operation=dict(groups),
                  input_sha256=sha256(inputs).hexdigest(), answers_sha256=sha256(answers).hexdigest(),
                  hold=sum(x == 'HOLD' for x in results.values()))
    return bytes(inputs), bytes(answers), report


def compare(expected, actual):
    want = expected.splitlines()
    got = actual.splitlines()
    require(len(got) == len(want), 'expected %d lines, got %d' % (len(want), len(got)))
    for i, (a, b) in enumerate(zip(want, got), 1):
        require(encode(json.loads(b.decode('utf-8'), object_pairs_hook=unique)) == a,
                'mismatch at line %d (%s)' % (i, json.loads(a)['id']))


def controls(expected):
    first, tail = expected.split(b'\n', 1)
    changed = json.loads(first)
    changed['result']['mask'] = 1
    for bad in [tail, expected + first + b'\n', encode(changed) + b'\n' + tail,
                first.replace(b'{"id":', b'{"id":"x","id":') + b'\n' + tail,
                first[:-1] + b',"extra":0}\n' + tail, tail + first + b'\n']:
        try:
            compare(expected, bad)
        except ValueError:
            continue
        raise ValueError('accepted a bad answer stream')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument('--emit', action='store_true')
    mode.add_argument('--answers', action='store_true')
    mode.add_argument('--compare', type=Path)
    mode.add_argument('--describe', action='store_true', help='print recomputed counts and digests')
    ap.add_argument('command', nargs=argparse.REMAINDER)
    args = ap.parse_args()
    data, expected, meta = corpus()
    if args.describe:
        print(json.dumps(meta, indent=2, sort_keys=True))
        return
    require(encode(meta) == encode(json.loads((HERE / 'corpus.json').read_bytes(),
                                               object_pairs_hook=unique)), 'corpus changed')
    if args.emit or args.answers:
        sys.stdout.buffer.write(data if args.emit else expected)
        return
    controls(expected)
    cmd = args.command[1:] if args.command[:1] == ['--'] else args.command
    if args.compare:
        actual = args.compare.read_bytes()
    else:
        actual = subprocess.run(cmd or ['node', str(HERE / 'planner.mjs')], input=data,
                                stdout=subprocess.PIPE, timeout=120, check=True).stdout
    compare(expected, actual)
    print('Matched', meta['records'], 'finite cases.', meta['by_operation'], 'Six negative controls rejected.')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, subprocess.SubprocessError) as e:
        sys.exit(str(e))
