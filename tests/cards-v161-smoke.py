from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '.'); html=(root/'index.html').read_text(); out=Path('/mnt/data')
mock='''<script>Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>m={}}})()});localStorage.setItem('bereit_lang','de');</script>'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,theme in [(320,'dark'),(390,'dark'),(430,'light')]:
  c=b.new_context(viewport={'width':w,'height':844},color_scheme=theme); pg=c.new_page(); errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.set_content(mock+html,wait_until='domcontentloaded');pg.evaluate('setMode("helfer");show("home")')
  def check(ok,label):
   assert ok,(w,label,errs);print('PASS',w,theme,label,flush=True)
  def images(selector):
   pg.wait_for_function('(s)=>[...document.querySelectorAll(s)].every(x=>x.complete&&x.naturalWidth>0)',arg=selector)
   return pg.locator(selector).evaluate_all('xs=>xs.map(x=>x.src)')
  a=images('#homeH .qx .v160-quickphoto');check(len(a)==6 and len(set(a))==6,'six unique home visuals decoded');check(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),'home no horizontal overflow');check(pg.locator('#nav button').count()==6,'six tabs preserved');
  if w==390:pg.screenshot(path=str(out/'BEREIT_v161_Start.png'),full_page=True)
  pg.locator('#homeH .qx [data-tab="devices"]').click();check(pg.locator('#devices').is_visible(),'equipment route works');pg.evaluate('show("home")');pg.locator('#homeH .qx [data-open="la"]').click();check(pg.locator('#la').is_visible(),'practice route works');pg.locator('#nav [data-tab="v157-net"]').click(); n=images('.v161-netphoto');check(len(n)==7 and len(set(n))==7,'seven distinct network visuals decoded');check(len(set(a+n))==13,'no reused images across thirteen cards');check(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),'network no horizontal overflow');check(pg.locator('.v161-netcard .v157-tag').count()==7,'all planned labels preserved');
  if w==390:pg.screenshot(path=str(out/'BEREIT_v161_Netzwerk.png'),full_page=True)
  for k in ['memory','prevent','readiness','simulator','connect','field','human']:
   pg.locator(f'[data-v157="net:{k}"]').click();check(pg.locator('.v161-detailphoto').count()==1 and pg.locator('.v161-detailphoto').evaluate('(x)=>x.src') in n,'detail route and cover '+k);pg.locator('[data-v157="netroot"]').click()
  check(not errs,'no JS errors');c.close()
 b.close()
