import re,json,base64,hashlib,zipfile,sys
from pathlib import Path
from tempfile import TemporaryDirectory
def H(b):return hashlib.sha256(b).hexdigest()
def csp(s):return 'sha256-'+base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()
def build(base,page,out):
 with TemporaryDirectory() as td:
  P=Path(td)
  with zipfile.ZipFile(base) as z:
   for n in z.namelist():
    assert not n.startswith('/') and '..' not in Path(n).parts
   z.extractall(P)
  (P/'tax/index.html').write_bytes(Path(page).read_bytes())
  def patch_html(p,fn):
   s=p.read_text();old=re.search(r'<script>(.*?)</script>',s,re.S)[1];new=fn(old);p.write_text(s.replace(old,new).replace(csp(old),csp(new)))
  def digest(s,key):
   m=re.search(key+r'\s*=\s*(\{.*?\});',s,re.S);old=json.loads(m[1]);new={n:H((P/(n+'index.html' if not n or n.endswith('/') else n)).read_bytes()) for n in old};js=json.dumps(new,separators=(',',':'));return s[:m.start(1)]+js+s[m.end(1):],js
  old='2026-12-18-public-pilot-tax';new='2026-12-18-smart-tax-advisor'
  for rel in ['launch/index.html','verify/index.html']:
   p=P/rel
   patch_html(p,lambda s:s.replace(old,new))
   s=p.read_text().replace(old,new);p.write_text(s)
  p=P/'release-notes.txt';p.write_text(p.read_text()+'\nSmart tax advisor 2083/84: bilingual simple/advanced, combined retirement cap, budget-limited CIT, zero-tax feasibility, employer checks, manual special relief. Local estimate only; CA and browser qualification pending.\n')
  patch_html(P/'verify/index.html',lambda s:digest(s,'const EXPECTED')[0])
  p=P/'sw.js';s,js=digest(p.read_text(),'const ASSETS');s=re.sub(r'const VERSION = "[a-f0-9]+";',f'const VERSION = "{H(js.encode())}";',s);p.write_text(s)
  with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
   for p in sorted(P.rglob('*')):
    if p.is_file():z.write(p,p.relative_to(P))
if __name__=='__main__':build(*sys.argv[1:])
