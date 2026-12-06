import hashlib
import json
from pathlib import Path
from urllib.request import urlopen, Request

BASE = 'https://vampirerosalie.github.io/teachingnotes/'
def get_text(url):
    with urlopen(url, timeout=45) as response:
        return response.read().decode('utf-8')

catalog = get_text(BASE + 'materials.js?v=3.34')
for identifier in ['f3-bi-mar-2027-units56', 'f3-bi-mar-2027-listening']:
    assert catalog.count(identifier) == 1, identifier
march_pdf_line = next(line for line in catalog.splitlines() if 'f3-bi-mar-2027-units56' in line)
assert '47 pages' in march_pdf_line
index = get_text(BASE)
assert 'app.js?v=3.34' in index
app = get_text(BASE + 'app.js?v=3.34')
assert 'materials.js?v=3.34' in app
expected = [
    ('f3-bi-units5-6-march-2027.pdf', 42075451, '32494d882f00742cab4742d6210192a1ea2a8f78091ef4e884353fd802fa4883'),
    ('f3-bi-units5-6-march-2027-listening.mp3', 21905120, '9f0953c0f245339798feeae619fc3b8aebaacac4a49f425cde2168ea80c31e61'),
]
results = []
for name, size, digest in expected:
    sha = hashlib.sha256()
    length = 0
    url = BASE + 'assets/materials/' + name
    with urlopen(Request(url + '?v=3.34', headers={'Accept-Encoding': 'identity'}), timeout=60) as response:
        while chunk := response.read(1024 * 1024):
            sha.update(chunk)
            length += len(chunk)
    assert length == size, (name, length, size)
    assert sha.hexdigest() == digest, (name, sha.hexdigest(), digest)
    item = {'url': url, 'bytes': length, 'sha256': sha.hexdigest(), 'status': 'passed'}
    if name.endswith('.pdf'):
        item['pages'] = 47
    else:
        item['voice_status'] = 'under_revision'
        item['acceptance'] = 'Not accepted as the final voice; this check verifies only the unchanged published MP3 bytes.'
    results.append(item)
    print(json.dumps(item), flush=True)
Path(__file__).with_name('live_delivery_checks.json').write_text(json.dumps({'catalog': 'passed', 'pdf_pages': 47, 'cache_version': '3.34', 'audio_voice_status': 'under_revision', 'assets': results}, indent=2), encoding='utf-8')

