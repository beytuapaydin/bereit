"""Catalogue UI checks, Chromium with simulated localStorage."""
import pathlib,sys,os
from playwright.sync_api import sync_playwright
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
html=(root/'index.html').read_text()
mock='''<script>Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>m={}}})()});localStorage.setItem('bereit_lang','de');</script>'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,scheme in [(320,'dark'),(390,'dark'),(430,'light')]:
  c=b.new_context(viewport={'width':w,'height':844},color_scheme=scheme,locale='de-DE');page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(mock+html,wait_until='domcontentloaded');page.evaluate('setMode("helfer");show("scen")')
  def ck(cond,label):
   assert cond,label
   print(f'PASS {w}/{scheme}: {label}',flush=True)
  ck(page.locator('#slib [data-v157^="preview:"]').count()==6,'six catalogue concepts')
  ck(page.locator('#slib [data-v157^="preview:"] img').count()==6,'six thumbnail images')
  ck(page.evaluate('Array.from(document.querySelectorAll("#slib [data-v157^=preview] img, #slib .v159-hero-photo")).every(i=>i.complete && i.naturalWidth>0)'), 'embedded images decoded')
  ck(page.locator('#slib [data-v157^="preview:"]').all_text_contents()[0].find('In Planung')>=0,'planned status visible')
  if w==390: page.screenshot(path='/mnt/data/BEREIT_v159_Lernen.png',full_page=True)
  for i in range(1,7):
   page.locator(f'#slib [data-v157="preview:{i:02}"]').click();ck('In Planung' in page.locator('#v157-learnpanel').inner_text() and page.locator('#v157-learnpanel [data-v157^="begin:"]').count()==0,f'concept {i} has no playable action');page.locator('[data-v157="dashboard"]').click()
  page.locator('#slib [data-v157="filter:Knoten"]').click();ck(page.locator('#slib [data-v157^="preview:"]').count()==1,'topic filter');page.locator('#slib [data-v157="filter:all"]').click();ck(page.locator('#slib [data-v157^="preview:"]').count()==6,'reset topic filter')
  ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no overflow');ck(not errors,'no runtime errors');c.close()
 b.close()
