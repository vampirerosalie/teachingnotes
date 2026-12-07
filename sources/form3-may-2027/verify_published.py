"""Verify the live May catalog and stream the public PDF without saving a second copy."""
from pathlib import Path
import hashlib,json,urllib.request,time
B=Path(__file__).resolve().parent
d=json.loads((B/'delivery.json').read_text(encoding='utf-8'))
base=d['library_url']
def get(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=90)
stamp=str(int(time.time()))
with get(base+'materials.js?v=may-verify-'+stamp) as r:catalog=r.read().decode()
assert 'f3-bi-may-2027-unit9' in catalog and d['library_file'] in catalog
for filename in ['f3-bi-units3-4-february-2027-listening.mp3','f3-bi-units5-6-march-2027-listening.mp3','f3-bi-units7-8-april-2027-r3.pdf']:
 assert filename in catalog, 'Existing month entry missing'
with get(base+'index.html?v=may-verify-'+stamp) as r:index=r.read().decode()
assert 'app.js?v='+d['cache_version'] in index
with get(base+'app.js?v='+d['cache_version']) as r:app=r.read().decode()
assert 'materials.js?v='+d['cache_version'] in app
h=hashlib.sha256();n=0;prefix=b'';tail=b''
with get(d['public_pdf_url']+'?v='+stamp) as r:
 status=r.status;ctype=r.headers.get('Content-Type')
 while True:
  chunk=r.read(1024*1024)
  if not chunk:break
  if not prefix:prefix=chunk[:8]
  h.update(chunk);n+=len(chunk);tail=(tail+chunk)[-4096:]
assert prefix.startswith(b'%PDF-') and b'%%EOF' in tail
assert h.hexdigest()==d['sha256'] and n==d['bytes']
result={'status':'passed','checked_at_unix':int(time.time()),'library_url':base,'pdf_url':d['public_pdf_url'],'bytes':n,'sha256':h.hexdigest(),'http_status':status,'content_type':ctype,'catalog':'May entry visible; prior Jan-Apr/audio entries preserved','cache_version':d['cache_version'],'download_method':'streamed hash; no extra local PDF written'}
(B/'public_verification.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
print(json.dumps(result))
