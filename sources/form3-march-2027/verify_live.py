import hashlib
import json
from pathlib import Path
from urllib.request import urlopen, Request

BASE = 'https://vampirerosalie.github.io/teachingnotes/'
def get_text(url):
    with urlopen(url, timeout=45) as response:
        return response.read().decode('utf-8')

catalog = get_text(BASE + 'materials.js?v=3.33')
for identifier in ['f3-bi-mar-2027-units56', 'f3-bi-mar-2027-listening']:
    assert catalog.count(identifier) == 1, identifier
index = get_text(BASE)
assert 'app.js?v=3.33' in index
app = get_text(BASE + 'app.js?v=3.33')
assert 'materials.js?v=3.33' in app
expected = [
    ('f3-bi-units5-6-march-2027.pdf', 42073057, 'ec7f9cb4db5543a16e8a661261a27b737387b7e1689bac4e151c8a620b3adbfa'),
    ('f3-bi-units5-6-march-2027-listening.mp3', 21905120, '9f0953c0f245339798feeae619fc3b8aebaacac4a49f425cde2168ea80c31e61'),
]
results = []
for name, size, digest in expected:
    sha = hashlib.sha256()
    length = 0
    url = BASE + 'assets/materials/' + name
    with urlopen(Request(url, headers={'Accept-Encoding': 'identity'}), timeout=60) as response:
        while chunk := response.read(1024 * 1024):
            sha.update(chunk)
            length += len(chunk)
    assert length == size, (name, length, size)
    assert sha.hexdigest() == digest, (name, sha.hexdigest(), digest)
    item = {'url': url, 'bytes': length, 'sha256': sha.hexdigest(), 'status': 'passed'}
    results.append(item)
    print(json.dumps(item), flush=True)
Path(__file__).with_name('live_delivery_checks.json').write_text(json.dumps({'catalog': 'passed', 'assets': results}, indent=2), encoding='utf-8')
