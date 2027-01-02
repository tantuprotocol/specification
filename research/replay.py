# SPDX-License-Identifier: Apache-2.0
"""Fresh synthetic SQLite observations. No historical log or live grant is read."""
from contextlib import closing
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def initialize(db):
    with closing(sqlite3.connect(db)) as conn:
        conn.executescript("""
            CREATE TABLE counter (value INTEGER);
            INSERT INTO counter VALUES (0);
            CREATE TABLE receipts (operation TEXT PRIMARY KEY, result INTEGER);
        """)


def snapshot(db):
    # Use a second, read-only connection even after a normal exit.
    with closing(sqlite3.connect(db.as_uri() + '?mode=ro', uri=True)) as conn:
        value = conn.execute('SELECT value FROM counter').fetchone()[0]
        rows = dict(conn.execute('SELECT operation,result FROM receipts ORDER BY operation'))
        return dict(counter=value, receipts=rows)


def commit(db, operation, fault='none'):
    with closing(sqlite3.connect(db)) as conn:
        conn.execute('BEGIN IMMEDIATE')
        old = conn.execute('SELECT result FROM receipts WHERE operation=?', (operation,)).fetchone()
        if old:
            conn.rollback()
            return 'replay', old[0]
        conn.execute('UPDATE counter SET value=value+1')
        if fault == 'before':
            os._exit(41)
        value = conn.execute('SELECT value FROM counter').fetchone()[0]
        conn.execute('INSERT INTO receipts VALUES (?,?)', (operation, value))
        conn.commit()
        if fault == 'after':
            os._exit(42)
        return 'commit', value


def restart(root):
    for mode, exit_code in [('delivered', 0), ('withheld', 0), ('before', 41), ('after', 42)]:
        db = root / (mode + '.db')
        initialize(db)
        for step in range(3):
            if step == 1:
                child = subprocess.run([sys.executable, '-ISB', str(HERE), '--child', str(db), mode],
                                       timeout=20, capture_output=True)
                require(child.returncode == exit_code, mode)
                require(child.stdout == (b'confirmed\n' if mode == 'delivered' else b''), 'confirmation')
            if step == 2 and 'A' not in snapshot(db)['receipts']:
                require(commit(db, 'A') == ('commit', 1), 'retry')
            expected = int(step > 0 and (step == 2 or mode != 'before'))
            seen = snapshot(db)
            require(seen == dict(counter=expected, receipts={'A': 1} if expected else {}), 'restart')
            yield dict(id='restart/%s/%d' % (mode, step), point=['start', 'exit', 'reopen'][step],
                       exit=exit_code if step else None, observed=seen,
                       confirmed=bool(step and mode == 'delivered'))


def decision(x):
    if x.get('withdrawn') or x.get('buffered') or x.get('former') or x.get('content_changed'):
        return 'reject'
    if any(x.get(k) for k in ('registration_missing', 'gap', 'untrusted', 'target_changed')):
        return 'hold'
    if x.get('restored') and not x.get('fresh_approval'):
        return 'hold'
    if x.get('no_freshness') and not x.get('skip_freshness'):
        return 'hold'
    return 'permit' if x.get('dry_run') else 'execute'


def gate(root):
    patterns = [
        ('valid', {}, 'commit'),
        ('fresh_after_restore', dict(restored=True, fresh_approval=True), 'commit'),
        *[(k, {k: True}, 'reject') for k in ('withdrawn', 'buffered', 'former', 'content_changed')],
        *[(k, {k: True}, 'hold') for k in ('registration_missing', 'gap', 'no_freshness',
                                           'restored', 'target_changed', 'untrusted')],
        ('repeat', dict(prior=True), 'replay'),
        ('permit', dict(dry_run=True), 'permit'),
        ('unsafe', dict(no_freshness=True, skip_freshness=True), 'commit')
    ]
    for name, evidence, expected in patterns:
        db = root / ('gate-' + name + '.db')
        initialize(db)
        if evidence.get('prior'):
            commit(db, 'A')
        before = snapshot(db)
        answer = decision(evidence)
        if answer == 'execute':
            answer, value = commit(db, 'A')
            require(value == 1, name)
        after = snapshot(db)
        require(answer == expected, name)
        require(after['counter'] - before['counter'] == int(expected == 'commit'), name)
        require(len(after['receipts']) == after['counter'], name)
        yield dict(id='gate/' + name, evidence=evidence, answer=answer, before=before, after=after,
                   withdrawn_outside_receiver=name == 'unsafe', negative_control=name == 'unsafe')


def observers(root):
    for who in 'AB':
        db = root / ('receiver-' + who + '.db')
        initialize(db)
        commit(db, 'history')
        history = json.dumps({'operation': 'history', 'result': 1}, sort_keys=True).encode()
        pinned = sha256(history).hexdigest()
        for step in (['original', 'retry'] if who == 'A' else ['original', 'retry', 'restored', 'fresh']):
            # The receipt records history. Neither its hash nor its contents supply a grant.
            granted = who == 'A' or step in ('restored', 'fresh')
            approval_epoch = 2 if step == 'fresh' else 1
            current_epoch = 1 if who == 'A' else 2
            before = snapshot(db)
            outcome = 'hold'
            if granted and current_epoch == approval_epoch:
                outcome, value = commit(db, 'new')
                require(value == 2, 'changed replay value')
            after = snapshot(db)
            observed = json.dumps({'operation': 'history', 'result': after['receipts']['history']},
                                  sort_keys=True).encode()
            require(sha256(observed).hexdigest() == pinned, 'history changed')
            require(after['counter'] == 1 + int(who == 'A' or step == 'fresh'), 'authority')
            yield dict(id='observer/' + who + '/' + step, historical_sha256=pinned, current=current_epoch,
                       approved=approval_epoch, granted=granted, answer=outcome, before=before, after=after)


def replay():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        return [*restart(root), *gate(root), *observers(root)]


if __name__ == '__main__':
    if len(sys.argv) == 4 and sys.argv[1] == '--child':
        if commit(Path(sys.argv[2]), 'A', sys.argv[3]) == ('commit', 1) and sys.argv[3] == 'delivered':
            print('confirmed')
    else:
        result = replay()
        require(len(result) == len({r['id'] for r in result}) == 33, 'coverage')
        body = ''.join(json.dumps(x, sort_keys=True, separators=(',', ':')) + '\n' for x in result).encode()
        if sys.argv[1:] == ['--emit']:
            sys.stdout.buffer.write(body)
        else:
            require(not sys.argv[1:], 'use --emit or no arguments')
            require(body == HERE.with_name('observations.jsonl').read_bytes(), 'observations differ')
            print('Matched 33 new synthetic observations including one deliberately unsafe control.')
