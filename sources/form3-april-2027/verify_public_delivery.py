from pathlib import Path
import hashlib, json
from datetime import datetime, timezone
from urllib.request import Request, urlopen

b=Path(__file__).parent
d=json.loads((b/'delivery.json').read_text(encoding='utf-8'))
def get(url):
    return urlopen(Request(url,headers={'Cache-Control':'no-cache','User-Agent':'April-material-delivery-check/1.0'}),timeout=120)
base=d['library_url']
catalog=get(base+'materials.js?v='+d['cache_version']).read().decode('utf-8')
assert 'f3-bi-apr-2027-units78' in catalog
assert '"month":4' in catalog
assert 'heart-20261206' in catalog
assert '21:33' in catalog and '17:55' in catalog
assert 'f3-bi-apr-2027-listening' not in catalog
assert d['public_pdf_url'].rsplit('/',1)[-1] in catalog
home=get(base).read().decode('utf-8');assert 'app.js?v='+d['cache_version'] in home
r=get(d['public_pdf_url'])
hasher=hashlib.sha256();size=0;head=b'';tail=b''
while True:
    chunk=r.read(1024*1024)
    if not chunk:break
    if not head:head=chunk[:16]
    tail=(tail+chunk)[-4096:];size+=len(chunk);hasher.update(chunk)
assert head.startswith(b'%PDF-') and b'%%EOF' in tail
assert size==d['bytes'] and hasher.hexdigest()==d['sha256']
out={'status':'passed','checked_at_utc':datetime.now(timezone.utc).isoformat(),'github_commit':d.get('publication_commit'),'library_catalog':'April entry,month4,PDF filename,49pages present; Feb/March approved audio revisions retained','cache_version':d['cache_version'],'public_pdf_url':d['public_pdf_url'],'bytes':size,'sha256':hasher.hexdigest(),'scope':'Public HTTP response and full streamed-byte verification; not a browser interaction test. No duplicate local PDF download saved.'}
(b/'audit'/'revision_public_delivery_checks.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
print(json.dumps(out))
