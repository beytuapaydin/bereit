from pathlib import Path
import json, re, sys, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
r=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve(); out=Path(sys.argv[2]) if len(sys.argv)>2 else None
h=(r/'index.html').read_text(); data=json.loads((r/'data/language-coach-v172.json').read_text()); terms=json.loads(re.search(r'var T=(\[\[.*?\]\]);\nvar DICT_GROUPS',h).group(1)); assert len(terms)==596 and len(data['entries'])==174 and len(data['phrases'])==26 and len({t[0] for t in terms})==596
assert all(all(x.get(k) for k in ('de','en','tr')) and all(x['example'].get(k) for k in ('de','en','tr')) for x in data['entries'].values());print('PASS 596 unique terms, 174 definitions and examples, 26 phrases')
assert all((r/x['image']).is_file() for x in data['entries'].values() if x['image']);print('PASS all local images')
import base64,mimetypes
fixture=h
for d in data['entries'].values():
 path=d['image']
 if path:
  uri='data:'+mimetypes.guess_type(path)[0]+';base64,'+base64.b64encode((r/path).read_bytes()).decode();fixture=fixture.replace(json.dumps(path),json.dumps(uri))
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,theme in [(320,'dark'),(390,'dark'),(430,'light')]:
  ctx=b.new_context(viewport={'width':w,'height':844},color_scheme=theme,service_workers='block');pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  def load(seed=None):
   mock='<script>Object.defineProperty(window,"localStorage",{configurable:true,value:(()=>{let m='+json.dumps(seed or {})+';return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>m={}}})()});localStorage.setItem("bereit_lang","de");</script>'
   pg.set_content(mock+fixture,wait_until='domcontentloaded')
  def reload_sim():
   seed=pg.evaluate('({bereit_language_v168:localStorage.getItem("bereit_language_v168")})');pg.goto('about:blank');load(seed)
  load();print('ENV',w,'in-memory storage fixture',flush=True)
  def check(x,n):assert x,(w,n,errs);print('PASS',w,n,flush=True)
  pg.evaluate('localStorage.setItem("bereit_lang","de");setMode("helfer");show("dict")');check(pg.locator('#dict').is_visible(),'dictionary opens');check('596' in pg.locator('#d166-count').inner_text(),'all terms');pg.locator('#dqd').fill('Kopfpunktsicherung');pg.locator('.lc167-def summary').click();check('Beispielsatz' in pg.locator('.lc167-def').inner_text(),'example shown');check('Üst dayanak' in pg.locator('.lc167-def').inner_text(),'Turkish example');pg.locator('[data-lc168-fav]').click();check('1 Favoriten' in pg.locator('#lc168-status').inner_text(),'favorite count');pg.locator('[data-lc167-mode="favorites"]').click();check(pg.locator('#dlist .term').count()==1,'favorite list');reload_sim();pg.evaluate('setMode("helfer");show("dict")');pg.locator('[data-lc167-mode="favorites"]').click();check(pg.locator('#dlist .term').count()==1,'favorite restored from simulated storage');pg.locator('[data-lc168-fav]').click();check(pg.locator('#dlist .term').count()==0,'favorite removed');pg.locator('[data-lc167-mode="einsatz"]').click();check(pg.locator('#lc168-phrase-list article').count()==16,'16 Einsatzdeutsch phrases');pg.locator('#lc168-phrase-filter').select_option('Lage & Beobachtung');check(pg.locator('#lc168-phrase-list article').count()==5,'phrase filter');
  if w==390 and out:pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(out/'BEREIT_v168_Einsatzdeutsch.png'),full_page=True)
  pg.locator('[data-lc167-mode="funk"]').click();check(pg.locator('#lc168-phrase-list article').count()==10,'10 Funksprache phrases');check(pg.locator('[data-lc168-say]').count()==30,'phrase audio controls');pg.locator('[data-lc167-mode="train"]').click();check(pg.locator('#lc168-kind option').count()==4,'four training modes');pg.locator('#lc167-dir').select_option('tr-de');pg.locator('#lc167-cat').select_option('Leitern');pg.locator('[data-lc167-act="start"]').click();check(pg.locator('[data-lc167-opt]').count()==4,'four options');pg.locator('[data-lc167-opt]').first.click();check(pg.evaluate('Object.keys(JSON.parse(localStorage.getItem("bereit_language_v168")).records).length===1'),'answer persisted');check(pg.evaluate('Object.values(JSON.parse(localStorage.getItem("bereit_language_v168")).records).every(x=>x.attempts===1 && x.due>=Date.now()-2000 && x.due<=Date.now()+86400000+1000)'),'initial due date');
  if w==390 and out:pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(out/'BEREIT_v168_AdaptiveTraining.png'),full_page=True)
  pg.locator('[data-lc167-act="next"]').click();pg.locator('[data-lc167-act="again"]').click();reload_sim();pg.evaluate('setMode("helfer");show("dict")');check('1 geübt' in pg.locator('#lc168-status').inner_text(),'training restored from simulated storage');pg.locator('[data-lc167-mode="pictures"]').click();check(pg.locator('#dlist .term').count()==35,'35 picture cards');pg.locator('#dqd').fill('Hebekissen');pg.locator('.lc167-photo').scroll_into_view_if_needed();pg.wait_for_function('document.querySelector(".lc167-photo")?.naturalWidth>0');check(pg.locator('.lc167-photo').count()==1,'picture loads');pg.locator('.lc167-def summary').click();check('Beispielsatz' in pg.locator('.lc167-def').inner_text(),'picture explanation and example');check(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no horizontal overflow');check(not errs,'no page errors');
  if w==390 and out:pg.evaluate('scrollTo(0,0)');pg.screenshot(path=str(out/'BEREIT_v168_Bilderwoerterbuch.png'),full_page=True)
  ctx.close()
 b.close()

