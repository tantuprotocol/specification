# SPDX-License-Identifier: Apache-2.0
"""Deterministic public cases. Each record stands alone."""
from itertools import permutations, product
from copy import deepcopy

PROFILE = 'tantu/2026-12-30'
ORDERS = [''.join(p) for p in permutations('CMK')]


def model(rows, cols=(), goal=0, known=None, order='CMK'):
    n = len(rows)
    return dict(profile=PROFILE, rows=rows, allow=list(range(n)),
                known=[0] * n if known is None else known,
                columns=[dict(kind=k, values=v, cost=c) for k, v, c in cols],
                order=order, goal=goal)


def case(name, m=None, op='plan', **extra):
    q = dict(id=name, op=op, checks=[True] * 4)
    if m is not None:
        q['model'] = m
    q.update(extra)
    return q


def choice():
    rows = [[[i, 0, (i >> 1) ^ (i & 1)], [i & 1, 1, 0]] for i in range(4)]
    return model(rows, [(k, [0, 1, 0, 1], int(k == 'K')) for k in 'CMK'], known=[0, 0, 1, 1])


def plans():
    for order in ORDERS:
        yield case('choice/' + order, dict(choice(), order=order))
    yield case('choice/future', dict(choice(), goal='future'))
    yield case('choice/no-source', dict(choice(), columns=[]))
    # Raw code order is deliberately different from first appearance.
    rows = [[[i, i, 0]] for i in range(3)]
    tri = model(rows, [('C', [40, 3, 1], 0)])
    for k in 'CMK':
        simple = model(rows, [(k, [40, 3, 1], int(k == 'K'))])
        for i, v in enumerate([None, '0', '10', '11', '000', 0, True]):
            w = [0, v if k == 'C' else None, v if k == 'M' else None, [v] if k == 'K' else []]
            yield case('symbol/%s-%d' % (k, i), simple, 'decode', word=w)
    zero = dict(tri, known=[0, 1, 2], columns=[])
    for j, value in enumerate([None, '0', '', 0]):
        yield case('zero/%d' % j, zero, 'decode', word=[0, value, None, []])
    for i in range(4):
        q = case('binding/decode-%d' % i, tri, 'decode', word=[0, '00', None, []])
        q['checks'][i] = None
        yield q
    # The upper bounds are tested separately from one-past-the-end cases.
    yield case('limit/max-code', model([[[0, 65535, 65535]]], known=[65535]))
    yield case('rank/three', tri)
    for bits in ('00', '01', '10', '11', '', '0', '001', '1x', None, 1):
        yield case('decode/bits-' + repr(bits), tri, 'decode', word=[0, bits, None, []])
    for label, w in [('unknown', [1, '00', None, []]), ('extra', [0, '00', '', []]),
                     ('missing', None), ('bool', [False, '00', None, []])]:
        yield case('decode/' + label, tri, 'decode', word=w)
    both = model([[[i, 0, i]] for i in range(5)],
                 [('C', [3, 3, 3, 4, 4], 0), ('M', [2, 2, 1, 1, 1], 0),
                  ('K', [6, 7, 7, 7, 6], 65535)])
    yield case('rank/mixed', both)
    for i, w in enumerate(product(('0', '1'), ('0', '1'), (6, 7, 8))):
        yield case('mixed/%02d' % i, both, 'decode', word=[0, w[0], w[1], [w[2]]])
    for k in 'CM':
        yield case('rank/tuple-' + k, model(rows, [(k, [8, 8, 0], 0), (k, [5, 2, 5], 0)]))
    yield case('rank/mask-tie', model(rows, [('M', [1, 3, 7], 0)] * 2))
    yield case('rank/additive-K', model(rows, [('K', [1, 1, 2], 65535), ('K', [0, 1, 1], 65535)]))
    yield case('policy/unused', dict(tri, known=[0, 0, 0], allow=[0] * 3, rows=[[[0, 0, 0]]] * 3))
    yield case('policy/known', dict(tri, known=[0, 1, 2], allow=[0, 0, 1], columns=[]))
    yield case('policy/target', dict(tri, allow=[1, 1, 1], columns=[]))
    yield case('policy/uniform', dict(tri, allow=[0] * 3, rows=[[[0, 0, 0]]] * 3, columns=[]))
    path = [[[min(32, i + 1), int(i == 32), 0]] for i in range(33)]
    for g in (0, 'future'):
        yield case('later/' + str(g), model(path, [('M', list(range(33)), 0)], goal=g))
    yield case('limit/states-actions', model([[[i, 65535, 65535]] * 16 for i in range(1024)], goal=15))
    yield case('limit/columns', model([[[i, 1, i]] for i in range(8)],
               [('CMK'[b % 3], [(s >> (b % 3)) & 1 for s in range(8)], int(b % 3 == 2)) for b in range(12)]))
    # All binary one-action systems with two states, both known partitions,
    # all subsets of three separating sources and both observation horizons.
    for num, bits in enumerate(product(range(2), repeat=6)):
        rows = [[list(bits[:3])], [list(bits[3:])]]
        for known, mask, g in product(range(2), range(8), (0, 'future')):
            cols = [(k, [5, 1], int(k == 'K')) for j, k in enumerate('CMK') if mask >> j & 1]
            yield case('binary/%d-%d-%d-%s' % (num, known, mask, g),
                       model(rows, cols, g, [0, known], ORDERS[num % 6]))
    # Reproducible mixed menus without a platform random-number dependency.
    seed = 37
    def draw(n):
        nonlocal seed
        seed = (48271 * seed) % 2147483647
        return seed % n
    for i in range(144):
        n, a = 3 + draw(5), 1 + draw(3)
        rows = [[[draw(n), draw(2), draw(3)] for _ in range(a)] for _ in range(n)]
        cols = [(k, [draw(3) for _ in rows], (1 + draw(8)) if k == 'K' else 0) for k in 'CMKCMK']
        yield case('menus/%d' % i, model(rows, cols, 'future' if i % 2 else draw(a),
                                         [draw(2) for _ in rows], ORDERS[i % 6]))


def invalid():
    m = choice()
    for field in m:
        v = dict(m)
        del v[field]
        yield case('invalid/missing-' + field, v)
    yield case('invalid/extra', dict(m, actualState=0))
    for k, values in {
        'profile': ['tantu/2026-12-28', 'tantu/2026-12-29', '', None],
        'rows': [[], None, [[]], [[0]], [[[0, 0]]], [[[0, 0, 0, 0]]],
                 [m['rows'][0], []] + m['rows'][2:], [[[0, 0, 0]] * 17], [[[0, 0, 0]]] * 1025],
        'known': [[1], [0, 0, True, 1], None, [0, 0, 1, 65536]],
        'allow': [[], [0, 1, 2, -1], [0.5, 1, 2, 3]],
        'columns': [None, {}, [None], [m['columns'][0]] * 13],
        'goal': [True, '0', -1, 2, None], 'order': ['MCKK', 'CCK', 'cmk', 'MK', 0]
    }.items():
        for i, value in enumerate(values):
            yield case('invalid/%s-%d' % (k, i), dict(m, **{k: value}))
    for field in range(3):
        for j, x in enumerate([True, -1, 65536, '0', 0.25, None] + ([4] if field == 0 else [])):
            v = deepcopy(m)
            v['rows'][1][1][field] = x
            yield case('invalid/cell-%d-%d' % (field, j), v)
    for i, c in enumerate([dict(kind='X'), dict(kind='K', cost=0), dict(kind='M', cost=3),
                           dict(cost=1), dict(unknown=1), dict(cost=False), dict(values=[1]),
                           dict(values=[-1, 0, 1, 0]), dict(kind='K', cost=65536)]):
        v = deepcopy(m)
        v['columns'][0].update(c)
        yield case('invalid/column-%d' % i, v)
    for i in range(4):
        for v in (False, None, 1):
            q = case('agreement/%s-%s' % (i, v), m)
            q['checks'][i] = v
            yield q


def groups():
    def check(name, rows, actions, starts, safe=None):
        return case('group/' + name, model(rows), 'group', actions=actions, starts=starts,
                    safe=list(range(len(rows))) if safe is None else safe)
    copies = [[[s & ~(1 << a), 1, 0] for a in range(3)] for s in range(8)]
    for i in range(4):
        q = check('unbound-%d' % i, copies, [0], [7])
        q['checks'][i] = False
        yield q
    for mask in range(1, 8):
        yield check('copies-' + str(mask), copies, [i for i in range(3) if mask >> i & 1],
                    [7], list(range(1, 8)))
    yield check('multiple-starts', copies, [0, 1], [7, 3], list(range(1, 8)))
    yield check('duplicate', copies, [0, 0], [7])
    yield check('empty', copies, [0], [])
    yield check('missing-coverage', copies, [0], [7], [5])
    # Flipping a bit twice restores the final state but crosses an unsafe prefix.
    yield check('prefix', [[[1-s, 0, 0]] * 2 for s in range(2)], [0, 1], [0], [0])
    same = [[[0, 1, 2], [1, 3, 4], [s, 0, 0]] for s in range(2)]
    yield check('equivalent', deepcopy(same), [0, 1], [0])
    same[1][2][2] = 1
    yield check('future', deepcopy(same), [0, 1], [0])
    for field in (1, 2):
        t = [[[1, 0, 0], [1, 0, 0]] for _ in range(2)]
        t[1][0][field] = 1
        yield check('promise-' + str(field), t, [0, 1], [0])
    for n, bits in enumerate(product(range(2), repeat=12)):
        t = [[list(bits[j:j+3]) for j in (s, s+3)] for s in (0, 6)]
        yield check('binary-' + str(n), t, [0, 1], [0, 1])


def batches():
    a = ['a', False, 'fresh', [0, 4]]
    for i, proof in enumerate(('hit', 'miss', 'unknown', 'fresh')):
        for independent in (False, True):
            yield case('batch/proof-%d-%d' % (i, independent), op='batch',
                       batches=[[['a', independent, proof, [0, 4]]]])
    for i, batch in enumerate([[[a, a]], [[a], [a]], [[a, ['a', True, 'hit', [0, 4]], a]],
                               [[a, ['b', False, 'fresh', [1, 0]], a]],
                               [[['a', False, 'fresh', None], a]],
                               [[['a', True, 'fresh', [0, 4]], a]]]):
        yield case('batch/order-%d' % i, op='batch', batches=batch)
    for i in range(4):
        q = case('batch/revoked-%d' % i, op='batch', batches=[[a, a]])
        q['checks'][i] = False
        yield q


def cases():
    yield from plans()
    yield from invalid()
    yield from groups()
    yield from batches()
