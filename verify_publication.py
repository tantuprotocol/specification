# SPDX-License-Identifier: Apache-2.0
"""Check a Tantu release checkout locally without executing its examples."""
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
CODE = {'finite.md', 'specification.md', 'examples.md', 'execution_checks.py', 'verify_publication.py'}
DOCS = {'README.md', 'whitepaper.md', 'whitepaper.pdf', 'CONTRIBUTING.md',
        'GOVERNANCE.md', 'LICENSE-SCOPE.md', 'PATENTS.md', 'TRADEMARKS.md',
        'SECURITY.md', 'CODE_OF_CONDUCT.md', '.github/PULL_REQUEST_TEMPLATE.md'}
TERMS = {'LICENSE', 'NOTICE', 'LICENSE-DOCS'}

def require(ok, message):
    if not ok:
        raise SystemExit(message)

def data(name):
    path = ROOT / name
    require(path.resolve() == path and path.is_file(), 'Missing or linked file ' + name)
    return path.read_bytes()

p = json.loads(data('publication.json'))
require(set(p['files']) == CODE | DOCS | TERMS, 'Wrong publication inventory')
require(p['licensor'] == 'SILT LLC', 'Wrong licensor')
require(p['licenses'] == {'Apache-2.0': sorted(CODE | {'publication.json'}),
                          'CC-BY-4.0': sorted(DOCS)}, 'Wrong license map')
require(re.fullmatch(r'\d{4}-\d{2}-\d{2}', p['date']), 'Invalid release date')
require(p['documentation'] == 'https://tantuprotocol.org/docs/' + p['date'] + '/', 'Wrong docs')
for name, digest in p['files'].items():
    require(sha256(data(name)).hexdigest() == digest, 'Changed file ' + name)
require(p['files']['LICENSE'] == 'cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30', 'Apache text changed')
require(p['files']['LICENSE-DOCS'] == '9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411', 'CC text changed')
for name in ('execution_checks.py', 'finite.md', 'whitepaper.md'):
    require(('tantu/' + p['date']).encode() in data(name), 'Inconsistent edition in ' + name)
for name in ('README.md', 'LICENSE-SCOPE.md', 'whitepaper.md'):
    require(b'CC BY 4.0' in data(name) and b'SILT LLC' in data(name), 'Missing credit in ' + name)
require(b'Apache-2.0' in data('finite.md') and data('whitepaper.pdf').startswith(b'%PDF-'), 'Incomplete release')
print('Verified Tantu', p['date'], 'and', len(p['files']), 'published files')
