import hashlib
import json
import sys
from pathlib import Path
from urllib.request import urlopen, Request

BASE = 'https://vampirerosalie.github.io/teachingnotes/'
def get_text(url):
    with urlopen(url, timeout=45) as response:
        return response.read().decode('utf-8')

catalog = get_text(BASE + 'materials.js?v=3.37')
for identifier in ['f3-bi-mar-2027-units56', 'f3-bi-mar-2027-listening']:
    assert catalog.count(identifier) == 1, identifier
march_pdf_line = next(line for line in catalog.splitlines() if 'f3-bi-mar-2027-units56' in line)
assert '47 pages' in march_pdf_line
index = get_text(BASE)
assert 'app.js?v=3.37' in index
app = get_text(BASE + 'app.js?v=3.37')
assert 'materials.js?v=3.37' in app
expected = [
    ('f3-bi-units5-6-march-2027.pdf', 42075695, 'b95322d19d5ef3d2f90800cb92ad0a7e3c7352dae5afdd664a250d6b51115854'),
    ('f3-bi-units5-6-march-2027-listening.mp3', 15595927, 'fead872ea93b2602c190de9c64611810160907be848e31f811dafbc5b2ed3ba2'),
]
results = []
if '--pdf-only' in sys.argv:
    expected = expected[:1]
for name, size, digest in expected:
    sha = hashlib.sha256()
    length = 0
    url = BASE + 'assets/materials/' + name
    with urlopen(Request(url + '?v=3.37', headers={'Accept-Encoding': 'identity'}), timeout=60) as response:
        while chunk := response.read(1024 * 1024):
            sha.update(chunk)
            length += len(chunk)
    assert length == size, (name, length, size)
    assert sha.hexdigest() == digest, (name, sha.hexdigest(), digest)
    item = {'url': url, 'bytes': length, 'sha256': sha.hexdigest(), 'status': 'passed'}
    if name.endswith('.pdf'):
        item['pages'] = 47
    else:
        item['voice_status'] = 'user_selected_for_publication'
        item['acceptance'] = 'User explicitly selected this Drive recording for publication; this check verifies its exact bytes.'
    results.append(item)
    print(json.dumps(item), flush=True)
Path(__file__).with_name('live_delivery_checks.json').write_text(json.dumps({'catalog': 'passed', 'pdf_pages': 47, 'cache_version': '3.37', 'audio_voice_status': 'user_selected_for_publication', 'audio_byte_check': 'not_checked_pdf_only' if '--pdf-only' in sys.argv else 'passed', 'assets': results}, indent=2), encoding='utf-8')

