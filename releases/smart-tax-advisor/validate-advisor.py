import re,json,base64,hashlib,gzip,subprocess,urllib.request,urllib.parse,zipfile
from pathlib import Path
from html.parser import HTMLParser
P=Path('advisor')
def hashbytes(b): return hashlib.sha256(b).hexdigest()
def csp(s):return 'sha256-'+base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
def script_patch(path, fn):
 s=path.read_text(); scripts=re.findall(r'<script>(.*?)</script>',s,re.S)
 assert len(scripts)==1
 old=scripts[0];new=fn(old);s=s.replace(old,new).replace(csp(old),csp(new));path.write_text(s)

import functools,http.server,threading
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(P.resolve())))
threading.Thread(target=server.serve_forever,daemon=True).start()
# Reconciliation of the previous ZIP and updated package
base=Path('JanataOS-Cloudflare-Salary-Tax-2083-84.zip')
with zipfile.ZipFile(base) as z:
 original={n:hashbytes(z.read(n)) for n in z.namelist() if not n.endswith('/')}
current={str(p.relative_to(P)):hashbytes(p.read_bytes()) for p in P.rglob('*') if p.is_file()}
assert not set(original)-set(current)
changed=sorted(n for n in original if original[n]!=current[n]);added=sorted(set(current)-set(original))
print('Changed:',changed,'Added:',added,'Original:',len(original),'Current:',len(current))
# Verify all executable script syntax, explicit CSP hashes; main allows inline style.
class Parser(HTMLParser):
 def __init__(self):
  super().__init__();self.refs=[];self.ids=[]
 def handle_starttag(self,t,a):
  a=dict(a)
  if 'id' in a:self.ids.append(a['id'])
  for k in ('href','src'):
   if k in a:self.refs.append(a[k])
pages=list(P.rglob('*.html'));script_count=0;link_count=0
for page in pages:
 s=page.read_text()
 for tag,body in re.findall(r'(<script(?:\s[^>]*)?>)(.*?)</script>',s,re.S):
  if 'type="text/plain"' in tag or 'type="application/' in tag or not body.strip():continue
  assert csp(body) in s,(page,'CSP hash mismatch')
  subprocess.run(['node','--check','-'],input=body,text=True,check=True,capture_output=True);script_count+=1
 parser=Parser();parser.feed(s)
 if page==P/'tax/index.html':
  assert len(parser.ids)==len(set(parser.ids)),('duplicate IDs',parser.ids)
  dynamic_ids=set(re.findall(r"\$\('([^']+)'\)",s))
  assert dynamic_ids<=set(parser.ids),(dynamic_ids-set(parser.ids))
 for ref in parser.refs:
  u=urllib.parse.urlsplit(ref)
  if u.scheme or u.netloc or not u.path:continue
  path=(P/u.path.lstrip('/') if u.path.startswith('/') else page.parent/u.path)
  if path.is_dir():path=path/'index.html'
  assert path.exists(),(page,ref,path)
  link_count+=1
 # Local server request exact HTML bytes
 url='http://127.0.0.1:'+str(server.server_port)+'/'+str(page.relative_to(P))
 with urllib.request.urlopen(url,timeout=3) as r: assert r.read()==page.read_bytes()
# Manifest digest checks after both updates.
for file,pat in [('verify/index.html',r'const EXPECTED\s*=\s*(\{.*?\});'),('sw.js',r'const ASSETS\s*=\s*(\{.*?\});')]:
 s=(P/file).read_text();m=json.loads(re.search(pat,s,re.S).group(1))
 for k,v in m.items():assert hashbytes((P/(k+'index.html' if not k or k.endswith('/') else k)).read_bytes())==v,(file,k)
 print(file,len(m),'hashes verified')
print(len(pages),'exact byte HTTP pages; ',script_count,'JS syntax & CSP hashes; ',link_count,'static local links/assets')
print('new tax page compressed:',len(gzip.compress((P/'tax/index.html').read_bytes(),mtime=0)),'bytes')
