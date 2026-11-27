from pathlib import Path
from playwright.sync_api import sync_playwright
import sys, json, re, hashlib, base64
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
html=(root/'index.html').read_text(); keys=['saege','strom','leiter','trenn','bohr','mtrenn','saebel','zug','hebe','press','brech','heber','weste','tauch','sand','hyd','pm']
files={k:root/'img/dev-cover'/f'{k}.webp' for k in keys}
assert len({hashlib.sha256(p.read_bytes()).hexdigest() for p in files.values()})==17
print('PASS static 17 distinct image files')
cache=json.loads(re.search(r'const FILES = (\[.*?\]);',(root/'sw.js').read_text()).group(1))
assert all('./img/dev-cover/'+k+'.webp' in cache for k in keys)
assert all((root/p.removeprefix('./')).exists() for p in cache)
print('PASS static all precache paths exist and include 17 new covers')
# Local HTTP navigation is blocked in this environment. Test-only data URL adapter for real packaged assets; no production change.
assets={str(p.relative_to(root)):'data:image/webp;base64,'+base64.b64encode(p.read_bytes()).decode() for p in files.values()}
assets.update({str(p.relative_to(root)):'data:image/svg+xml;base64,'+base64.b64encode(p.read_bytes()).decode() for p in (root/'img/dev').glob('*.svg')})
mock='''<script>Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>m={}}})()});localStorage.setItem('bereit_lang','de');const assetMap='''+json.dumps(assets)+''';const imageSrc=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');Object.defineProperty(HTMLImageElement.prototype,'src',{get:imageSrc.get,set(v){imageSrc.set.call(this,assetMap[String(v).replace(/^\\.\\//,'')]||v)}});</script>'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,theme in [(320,'dark'),(390,'dark'),(430,'light')]:
  c=b.new_context(viewport={'width':w,'height':844},color_scheme=theme);pg=c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_content(mock+html,wait_until='domcontentloaded');pg.evaluate('setMode("helfer");show("devices")')
  def check(ok,label):
   assert ok,(w,label,errs);print('PASS',w,theme,label,flush=True)
  cards=pg.locator('#devices .grid [data-dev]'); covers=pg.locator('.v162-cover')
  pg.wait_for_function('()=>[...document.querySelectorAll(".v162-cover")].length===17&&[...document.querySelectorAll(".v162-cover")].every(x=>x.complete&&x.naturalWidth>0)')
  check(cards.count()==17,'17 original devices');check(len(set(covers.evaluate_all('xs=>xs.map(x=>x.src)')))==17,'17 unique covers decoded');check(covers.evaluate_all('xs=>xs.every(x=>!x.classList.contains("v162-fallback"))'),'no fallback used');check(pg.locator('#v162-devnote').is_visible(),'illustration disclosure visible');check(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no horizontal page overflow');check(cards.evaluate_all('xs=>new Set(xs.map(x=>Math.round(x.getBoundingClientRect().left))).size===2'),'two columns');check(pg.locator('#nav button').count()==6,'six tabs retained')
  if w==390:
   pg.screenshot(path='/mnt/data/BEREIT_v162_Geraete_Mobil.png')
   pg.set_viewport_size({'width':390,'height':1750});pg.screenshot(path='/mnt/data/BEREIT_v162_Geraete.png',full_page=True);pg.set_viewport_size({'width':390,'height':844})
  pg.locator('[data-dcf="lift"]').click();check(cards.locator('visible=true').count()==5,'Heben filter 5');pg.locator('[data-dcf="all"]').click();pg.locator('#dq').fill('säge');check(cards.locator('visible=true').count()<17 and pg.locator('#devices [data-dev="saege"]').is_visible() and pg.locator('#devices [data-dev="saebel"]').is_visible(),'search works');pg.locator('#dq').fill('');check(cards.locator('visible=true').count()==17,'clear search restores 17')
  for k in keys:
   pg.locator(f'#devices [data-dev="{k}"]').click();check(pg.locator('#device').is_visible() and pg.locator('#dhero .dic').count()==1 and pg.locator('#device .seg button').count()==4,'original detail and tabs '+k);pg.evaluate('show("devices")')
  # Trigger fallback by dispatching error to original image; adapter decodes original SVG.
  pg.locator('#devices [data-dev="saege"] .v162-cover').evaluate('(x)=>x.dispatchEvent(new Event("error"))');pg.wait_for_function('()=>{let x=document.querySelector(\'#devices [data-dev="saege"] .v162-cover\');return x.classList.contains("v162-fallback")&&x.complete&&x.naturalWidth>0}')
  check(True,'SVG fallback decodes');check(not errs,'no JavaScript errors');c.close()
 b.close()
