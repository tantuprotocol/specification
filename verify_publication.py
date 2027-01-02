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
GUIDE = {"date":"2027-01-02","tag":"docs-2027-01-02-r2","pages":["index","architecture","concepts","protocols","handoff","finite-example","model","observations","local-execution","coordination","finite-checks","introduction","quickstart","specification","schema","encoding","decisions","apply","receipts","recovery","late-replies","readers","evidence","security","interop","bindings","workflows","examples","worked-example","conformance","checks","testing","host-tests","references","whitepaper","evolution"],"agreements":["tantu/2026-12-30","tantu/2026-12-28"],"items":["LICENSE","LICENSE-DOCS","NOTICE","README.md","apply.md","architecture.md","bindings.md","checks.md","concepts.md","conformance.md","coordination.md","decisions.md","encoding.md","evidence.md","evolution.md","examples.md","finite-checks.md","finite-example.md","handoff.md","handoff.py","host-tests.md","index.md","interop.md","introduction.md","isolate.py","late-replies.md","local-execution.md","manifest.json","model.md","observations.md","protocols.md","quickstart.md","readers.md","receipts.md","recovery.md","references.md","resources/finite.md","resources/local-only.json","resources/outcomes.json","resources/pairs.json","schema.md","security.md","specification.md","testing.md","verify.py","whitepaper.md","wire/README.md","wire/SHA256SUMS.txt","wire/boundaries.json","wire/carriers.py","wire/check.py","wire/decisions.json","wire/frame.schema.json","wire/output-bytes.hex.json","wire/proposal.json","wire/proposal.schema.json","wire/receipt.example.json","wire/receipt.schema.json","wire/specification.md","wire/tantu-wire-2026-12-28.zip","wire/tantu-wire-2026-12-28.zip.sha256","worked-example.md","workflows.md"]}
PREFIX = 'docs/' + GUIDE['date'] + '/'
DOCZIP = 'docs/tantu-docs-' + GUIDE['date'] + '.zip'
GUIDE_FILES = {PREFIX + n for n in GUIDE['items']} | {DOCZIP, DOCZIP + '.sha256'}
ARCHIVES = {KIT} | {n for n in GUIDE_FILES if n.endswith('.zip')}
NOTICES = {PREFIX + n for n in TERMS}
PROSE = {n for n in GUIDE_FILES if n.endswith('.md') and '/resources/' not in n and not n.endswith('/wire/specification.md')}
CODE |= GUIDE_FILES - PROSE - ARCHIVES - NOTICES
DOCS |= PROSE
TERMS |= NOTICES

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
require(set(p['files']) == CODE | DOCS | TERMS | ARCHIVES, 'Wrong publication inventory')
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
require(p['guide'] == dict(date=GUIDE['date'], tag=GUIDE['tag'], manifest=PREFIX + 'manifest.json',
                           archive=DOCZIP, agreements=GUIDE['agreements']), 'Wrong documentation scope')
require(GUIDE['agreements'] == ['tantu/' + p['date'], 'tantu/2026-12-28'], 'Wrong agreement identifiers')
for name in ('LICENSE', 'LICENSE-DOCS', 'NOTICE', KIT, KIT + '.sha256',
             'wire/proposal.json', 'wire/output-bytes.hex.json', 'wire/proposal.schema.json'):
    require(data(PREFIX + name) == data(name), 'Guide differs from ' + name)
require(data(PREFIX + 'resources/finite.md') == data('finite.md'), 'Different finite text')
require(data(PREFIX + 'wire/specification.md') == data('specification.md'), 'Different file text')
guide = json.loads(data(PREFIX + 'manifest.json'), object_pairs_hook=unique)
require(set(guide['files']) == set(GUIDE['items']) - {'manifest.json'}, 'Wrong guide inventory')
require(all(guide[k] == GUIDE[k] for k in ('date', 'tag', 'pages', 'agreements')), 'Wrong guide edition')
for name, digest in guide['files'].items():
    require(digest == p['files'][PREFIX + name], 'Wrong guide digest ' + name)
require(data(DOCZIP + '.sha256') == (p['files'][DOCZIP] + '  ' + Path(DOCZIP).name + chr(10)).encode(), 'Wrong guide checksum')
with ZipFile(BytesIO(data(DOCZIP))) as z:
    items = sorted(GUIDE['items'])
    require(z.namelist() == [Path(DOCZIP).stem + '/' + n for n in items] and not z.comment, 'Wrong guide ZIP inventory')
    for i, n in zip(z.infolist(), items):
        b = data(PREFIX + n)
        require(i.external_attr >> 16 == 0o100644 and not i.extra and not i.comment and i.file_size == len(b)
                and z.read(i) == b, 'Wrong guide ZIP member ' + n)
print('Verified Tantu', p['date'], 'and', len(p['files']), 'published files')
print('Documentation', GUIDE['tag'], len(GUIDE['pages']), 'chapters', p['files'][DOCZIP])
