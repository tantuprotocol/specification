# SPDX-License-Identifier: Apache-2.0
"""Check a Tantu release checkout locally without executing its examples."""
from hashlib import sha256
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
KIT = 'wire/tantu-wire-2026-12-28.zip'
CODE = {'.github/workflows/verify.yml',
        'conformance/cases.py',
        'conformance/check.py',
        'conformance/corpus.json',
        'conformance/mutations.py',
        'conformance/oracle.py',
        'conformance/planner.mjs',
        'research/a-fresh-agent-takes-over.py',
        'research/observations.jsonl',
        'research/replay.py',
        'research/what-a-handoff-leaves-out.py',
        'research/when-a-write-is-still-valid.py',
        'research/which-checks-need-to-run-again.py',
        'verify.py'} | {
        'wire/proposal.json', 'wire/proposal.schema.json', 'wire/output-bytes.hex.json', 'wire/reader.py', 'wire/tantu-wire-2026-12-28.zip.sha256',
        'finite.md', 'specification.md', 'examples.md', 'execution_checks.py', 'verify_publication.py'}
DOCS = {'CHANGELOG.md', 'conformance/README.md', 'research/README.md', 'README.md', 'whitepaper.md', 'whitepaper.pdf', 'CONTRIBUTING.md',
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

def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'Duplicate manifest key')
    return dict(pairs)

p = json.loads(data('publication.json'), object_pairs_hook=unique)
require(set(p['files']) == CODE | DOCS | TERMS | {KIT}, 'Wrong publication inventory')
require(p['verification'] == {'profile': 'tantu/2026-12-30', 'corpus': 'conformance/corpus.json',
                              'workflow': '.github/workflows/verify.yml', 'observations': 'research/observations.jsonl',
                              'origin': 'synthetic', 'records': 33}, 'Wrong verification scope')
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
from io import BytesIO
from zipfile import ZipFile
require(p['distribution'] == {'archive': KIT, 'profile': 'tantu/2026-12-28',
                              'licenses': 'upstream/LICENSE-SCOPE.md'}, 'Wrong distribution')
require(data(KIT + '.sha256') == (p['files'][KIT] + '  ' + Path(KIT).name + '\n').encode(), 'ZIP checksum')
with ZipFile(BytesIO(data(KIT))) as z:
    root = Path(KIT).stem + '/'
    names = z.namelist()
    require(len(set(names)) == len(names) and all(n.startswith(root) and '..' not in n for n in names), 'ZIP names')
    require(sum(n.file_size for n in z.infolist()) < 1000000 and z.testzip() is None, 'ZIP data')
    require(not z.comment and all(not a.extra and not a.comment for a in z.infolist()), 'Unexpected ZIP metadata')
    inner = json.loads(z.read(root+'publication.json'), object_pairs_hook=unique)
    require(inner['profile'] == 'tantu/2026-12-28', 'Wrong wire profile')
    require(set(names) == {root+n for n in set(inner['files']) | {'publication.json','verify.py','SHA256SUMS'}}, 'ZIP inventory')
    for name, digest in inner['files'].items():
        require(sha256(z.read(root+name)).hexdigest() == digest, 'ZIP file ' + name)
    for name in ('proposal.json','proposal.schema.json','output-bytes.hex.json'):
        require(z.read(root+'wire/'+name) == data('wire/'+name), 'ZIP input ' + name)
    require(z.read(root+'reader.py') == data('wire/reader.py'), 'ZIP reader')
    require(z.read(root+'wire/specification.md') == data('specification.md'), 'ZIP specification')
    require(z.read(root+'upstream/examples.md') == data('examples.md'), 'ZIP examples')
print('Verified Tantu', p['date'], 'and', len(p['files']), 'published files')
