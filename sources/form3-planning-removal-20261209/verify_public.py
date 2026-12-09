from pathlib import Path
import urllib.request,json,hashlib,time,concurrent.futures
B=Path(__file__).resolve().parent
base='https://vampirerosalie.github.io/teachingnotes/'
def get(url):return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=120)
stamp=str(int(time.time()))
with get(base+'materials.js?v='+stamp) as r:catalog=r.read().decode()
expected=json.loads((B/'publication_elements.json').read_text(encoding='utf-8'))
expected_catalog=next(e['content'] for e in expected if e['path']=='dist/materials.js')
assert catalog.strip()==expected_catalog.strip()
with get(base+'index.html?v='+stamp) as r:assert 'app.js?v=3.47' in r.read().decode()
with get(base+'app.js?v=3.47') as r:assert 'materials.js?v=3.47' in r.read().decode()
def check(d):
 h=hashlib.sha256();n=0;tail=b'';prefix=b''
 with get(d['public_url']+'?v='+stamp) as r:
  assert r.status==200
  while True:
   data=r.read(1024*1024)
   if not data:break
   if not prefix:prefix=data[:8]
   n+=len(data);h.update(data);tail=(tail+data)[-4096:]
 assert prefix.startswith(b'%PDF-') and b'%%EOF' in tail
 assert n==d['bytes'] and h.hexdigest()==d['sha256']
 return {'month':d['month'],'bytes':n,'sha256':h.hexdigest(),'url':d['public_url'],'status':'passed'}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:results=list(ex.map(check,json.loads((B/'deliveries.json').read_text())))
report={'status':'passed','cache_version':'3.47','catalog_exact':True,'files':results,'method':'Streamed hashes, no extra local PDFs','checked_at_unix':int(time.time())}
(B/'public_verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report))
