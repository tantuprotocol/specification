# SPDX-License-Identifier: Apache-2.0
"""Small-model oracle. All-pairs distinguishability, hitting sets and permutations."""
from itertools import combinations, permutations

PROFILE = 'tantu/2026-12-30'
STOP = 'HOLD'


def code(x):
    return type(x) is int and 0 <= x <= 65535


def sequence(xs, n):
    return type(xs) is list and len(xs) == n


def valid(m):
    if type(m) is not dict or set(m) != set('profile rows known allow columns goal order'.split()):
        return False
    t, obs, g, order = m['rows'], m['columns'], m['goal'], m['order']
    if m['profile'] != PROFILE or not isinstance(order, str) or sorted(order) != list('CKM'):
        return False
    if not isinstance(t, list) or not 1 <= len(t) <= 1024 or not isinstance(t[0], list):
        return False
    n, k = len(t), len(t[0])
    if not 1 <= k <= 16 or not (g == 'future' or code(g) and g < k):
        return False
    for row in t:
        if not sequence(row, k) or not all(sequence(c, 3) and all(map(code, c)) and c[0] < n for c in row):
            return False
    def vector(x):
        return sequence(x, n) and all(map(code, x))
    if not (vector(m['known']) and vector(m['allow']) and isinstance(obs, list) and len(obs) <= 12):
        return False
    for c in obs:
        if type(c) is not dict or set(c) != {'kind', 'cost', 'values'}:
            return False
        if c['kind'] not in ('C', 'M', 'K') or not code(c['cost']) or not vector(c['values']):
            return False
        if (c['kind'] == 'K') != (c['cost'] > 0):
            return False
    return True


def future(t):
    """Separate a pair if a finite word distinguishes it. No partition IDs in the loop."""
    pairs = list(combinations(range(len(t)), 2))
    apart = {(i, j) for i, j in pairs if any(a[1:] != b[1:] for a, b in zip(t[i], t[j]))}
    while True:
        more = {(i, j) for i, j in pairs if (i, j) not in apart and any(
            (a[0], b[0]) in apart or (b[0], a[0]) in apart for a, b in zip(t[i], t[j]))}
        if not more:
            break
        apart |= more
    labels, reps = [], []
    for i in range(len(t)):
        r = next((j for j in reps if (j, i) not in apart), i)
        if r == i:
            reps.append(i)
        labels.append(reps.index(r))
    return labels


def plan(m, query=None):
    if not valid(m):
        return STOP
    t, g, cols, known, allow = (m[x] for x in ('rows', 'goal', 'columns', 'known', 'allow'))
    target = future(t) if g == 'future' else [r[g][1:] for r in t]
    needs = set()
    for i, j in combinations(range(len(t)), 2):
        if allow[i] == allow[j] or (known[i] == known[j] and target[i] != target[j]):
            separates = sum(1 << h for h, c in enumerate(cols) if c['values'][i] != c['values'][j])
            if allow[i] == allow[j] and (known[i] != known[j] or separates or target[i] != target[j]):
                return STOP
            if target[i] != target[j]:
                if not separates:
                    return STOP
                needs.add(separates)

    def tuples(mask, kind):
        data = [c['values'] for i, c in enumerate(cols) if mask >> i & 1 and c['kind'] == kind]
        return list(zip(*data)) if data else [()] * len(t)

    best = {}
    for size in range(len(cols) + 1):
        for subset in combinations(range(len(cols)), size):
            mask = sum(1 << i for i in subset)
            if any(mask & need == 0 for need in needs):
                continue
            cm = tuple((len(set(tuples(mask, k))) - 1).bit_length() for k in 'CM')
            cost = cm + (sum(cols[i]['cost'] for i in subset),)
            best[cost] = min(mask, best.get(cost, mask))
    if not best:
        return STOP
    def dominates(a, b):
        return a != b and all(x <= y for x, y in zip(a, b))
    frontier = sorted([mask, *cost] for cost, mask in best.items() if not any(
        dominates(other, cost) for other in best))
    winner = min(best, key=lambda v: tuple(v['CMK'.index(k)] for k in m['order']))
    mask = best[winner]
    def symbols(kind, width):
        ts = tuples(mask, kind)
        alphabet = list(dict.fromkeys(ts))
        return [format(alphabet.index(x), '0%db' % width) if width else None for x in ts]
    words = [[k, c, b, list(probes)] for k, c, b, probes in zip(
        known, symbols('C', winner[0]), symbols('M', winner[1]), tuples(mask, 'K'))]
    if query is not None:
        if not sequence(query, 4) or not code(query[0]) or type(query[3]) is not list or not all(map(code, query[3])):
            return STOP
        return target[words.index(query)] if query in words else STOP
    return dict(mask=mask, frontier=frontier, target=target, words=words)


def concurrent(q):
    m, starts, group, safe = (q[k] for k in ('model', 'starts', 'actions', 'safe'))
    if not valid(m) or not starts or not group or len(set(group)) != len(group):
        return STOP
    t = m['rows']
    if any(not code(x) or x >= len(t) for x in starts + safe) or any(
            not code(a) or a >= len(t[0]) for a in group):
        return STOP
    # The test adapter bounds order enumeration. This is not a protocol limit.
    if len(group) > 6:
        raise ValueError('adapter limit')
    blocks = future(t)
    for start in starts:
        if start not in safe:
            return STOP
        reached = {}
        for order in permutations(group):
            s = start
            for i, a in enumerate(order):
                step = t[s][a]
                if step[1:] != t[start][a][1:] or step[0] not in safe:
                    return STOP
                s = step[0]
                if reached.setdefault(frozenset(order[:i+1]), blocks[s]) != blocks[s]:
                    return STOP
    return 'PASS'


def local(batches):
    """Synthetic evidence. Proof labels come from a trusted host, never from a caller."""
    answers, evaluated = [], []
    for batch in batches:
        seen = set()
        for req in batch:
            key, review, proof, result = req
            if not review and key in seen:
                answers.append(next(r[3] for r in batch if r[0] == key and not r[1]))
                continue
            if review or proof in ('fresh', 'miss'):
                evaluated.append(key)
            elif proof != 'hit':
                return STOP
            if result is None:
                return STOP
            answers.append(result)
            if not review:
                seen.add(key)
    return dict(answers=answers, evaluated=evaluated)


def solve(q):
    if q['checks'] != [True] * 4 or any(type(x) is not bool for x in q['checks']):
        return STOP
    if q['op'] == 'group':
        return concurrent(q)
    if q['op'] == 'batch':
        return local(q['batches'])
    if q['op'] == 'decode' and q.get('word') is None:
        return STOP
    return plan(q['model'], q.get('word'))
