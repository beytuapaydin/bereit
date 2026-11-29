from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,json,re,base64,xml.etree.ElementTree as ET
r=Path(sys.argv[1] if len(sys.argv)>1 else '.'); h=(r/'index.html').read_text(); files=list((r/'img/kn-preview').glob('*.svg')); assert len(files)==18
for f in files: ET.parse(f)
print('PASS 18 valid SVG files')
cache=json.loads(re.search(r'const FILES = (\[.*?\]);',(r/'sw.js').read_text()).group(1));assert all((r/x.removeprefix('./')).exists() for x in cache);print('PASS all cache paths exist')
covers=list((r/'img/kn-cover').glob('*.webp')); assert len(covers)==18
assets={str(f.relative_to(r)):'data:image/'+('webp' if f.suffix=='.webp' else 'svg+xml')+';base64,'+base64.b64encode(f.read_bytes()).decode() for f in files+covers}
mock='''<script>Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>m={}}})()});localStorage.setItem('bereit_lang','de');const assetMap='''+json.dumps(assets)+''';const sd=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:sd.get,set(v){sd.set.call(this,assetMap[String(v).replace(/^\\.\\//,'')]||v)}});</script>'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,theme in [(320,'dark'),(390,'dark'),(430,'light')]:
  pg=b.new_page(viewport={'width':w,'height':844},color_scheme=theme); errors=[];pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content(mock+h,wait_until='domcontentloaded');pg.evaluate('setMode("helfer");show("knots")'); cards=pg.locator('.v164-kcard')
  def check(x,n):
   assert x,(w,n,errors);print('PASS',w,n,flush=True)
  pg.wait_for_function('()=>[...document.querySelectorAll(".v164-kcard img")].every(i=>i.complete&&i.naturalWidth>0)');check(cards.count()==18,'18 cards and decoded previews');check(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no horizontal overflow');check(cards.evaluate_all('xs=>new Set(xs.map(x=>Math.round(x.getBoundingClientRect().left))).size===2'),'2 columns');check(pg.locator('#nav button').count()==6,'6 nav items');pg.locator('#v164-ksearch').fill('Mastwurf');check(pg.locator('.v164-kcard:visible').count()==1,'search');pg.locator('#v164-ksearch').fill('zzzz');check(pg.locator('#v164-kempty').is_visible(),'empty state');pg.locator('#v164-ksearch').fill('');pg.locator('[data-v164-filter="bunde"]').click();check(pg.locator('.v164-kcard:visible').count()==6,'Bunde filter');pg.locator('[data-v164-filter="all"]').click();check(pg.locator('.v164-kcard:visible').count()==18,'reset');
  check(cards.locator('img').evaluate_all('xs=>xs.every(x=>x.src.startsWith("data:image/webp"))'),'all local cover images');
  if w==390: pg.screenshot(path='/mnt/data/BEREIT_v165_Knoten.png');
  for key in cards.evaluate_all('xs=>xs.map(x=>x.dataset.kid)'):
   pg.locator(f'.v164-kcard[data-kid="{key}"]').click();check(pg.locator(f'#ksel [data-kn="{key}"]').evaluate('(b)=>b.classList.contains("on")'),'lesson '+key)
  check(not errors,'no runtime errors');pg.close()
 b.close()
