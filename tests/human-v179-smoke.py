from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve();html=(root/'index.html').read_text()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,theme in [(320,'dark'),(390,'dark'),(430,'light')]:
  c=b.new_context(viewport={'width':w,'height':844},color_scheme=theme,service_workers='block');pg=c.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
  mock='''<script>Object.defineProperty(window,'localStorage',{configurable:true,value:(()=>{const m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],snapshot:()=>JSON.stringify(m)}})()});localStorage.setItem('bereit_lang','de');</script>'''
  pg.set_content(mock+html,wait_until='domcontentloaded');pg.evaluate('setMode("helfer");show("v157-net")')
  def ck(cond,n):assert cond,(w,n,errors);print('PASS',w,n,flush=True)
  def click(a):pg.locator('[data-hu179="'+a+'"]').first.click()
  def fit():return pg.evaluate('document.documentElement.scrollWidth<=innerWidth')
  def shot(n):
   if w==390:pg.screenshot(path='/mnt/data/BEREIT_v179_'+n+'.png',full_page=True)
  ck(pg.locator('.v161-netcard').count()==7,'seven modules');ck('Lokaler Prototyp' in pg.locator('[data-v157="net:human"]').inner_text(),'human status');pg.locator('[data-v157="net:human"]').click();ck(pg.locator('.hu179-card').count()==8,'eight cards');ck(fit(),'hub width');shot('Mensch_Belastung');initial=pg.evaluate('localStorage.snapshot()')
  for a in ['factors','stress','fatigue','mental','team','after']:
   click(a);ck(pg.locator('.hu179-item').count()==2,a+' lessons');ck(pg.locator('.hu179-source').count()>=1,a+' sources');ck(fit(),a+' width');click('home')
  click('reflect');ck(pg.locator('.hu179-item').count()==3,'three reflection prompts');ck(pg.locator('#v157-net input,#v157-net textarea').count()==0,'no sensitive inputs');shot('Selbstreflexion');click('help');ck(pg.locator('a[href="tel:112"]').count()==1,'112');ck(pg.locator('a[href="tel:116123"]').count()==1,'116123');ck(pg.locator('a[href="tel:116117"]').count()==1,'116117');ck(fit(),'help width');shot('Hilfe');click('home');click('cases');ck(pg.locator('.hu179-item').count()==4,'four cases')
  for i,correct in enumerate([0,1,2,0]):
   for a in range(3):
    click('case:'+str(i));click('answer:'+str(a));ck(pg.locator('.hu179-option[disabled]').count()==3,f'case {i} option {a} locked');ck(('Passende Lernantwort' if a==correct else 'Lernimpuls') in pg.locator('#v157-net [role=status]').inner_text(),f'case {i} option {a} feedback');ck(fit(),'case width');click('cases')
  click('case:0');click('answer:0');shot('Lernbeispiel');click('cases');click('home');click('sources');ck(pg.locator('.hu179-source').count()==7,'seven source links');ck(pg.evaluate('localStorage.snapshot()')==initial,'no localStorage changes');pg.locator('[data-v157="netroot"]').click();ck(pg.locator('.v161-netcard').count()==7,'return to network');ck(not errors,'no JS errors');c.close()
 b.close()
