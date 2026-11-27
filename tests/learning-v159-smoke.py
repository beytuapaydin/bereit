"""Chromium DOM smoke test with in-memory storage. No network/PWA assertions.
Usage: python tests/learning-v157-smoke.py [root] [screenshot-directory]
Requires Python Playwright and a local Chromium executable.
"""
import sys, pathlib, os
from playwright.sync_api import sync_playwright
root=pathlib.Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
out=pathlib.Path(sys.argv[2]) if len(sys.argv)>2 else None
if out: out.mkdir(parents=True,exist_ok=True)
html=root.joinpath('index.html').read_text()
mock='''<script>Object.defineProperty(window,"localStorage",{value:(()=>{let m={};return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k],clear:()=>m={}}})()});localStorage.setItem('bereit_lang','de');</script>'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,scheme in [(320,'dark'),(390,'dark'),(430,'light')]:
  c=b.new_context(viewport={'width':w,'height':844},color_scheme=scheme,locale='de-DE');page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(mock+html,wait_until='domcontentloaded');page.evaluate('setMode("helfer");show("scen")')
  def ck(cond,label):
   assert cond,label
   print(f'PASS {w}/{scheme}: {label}')
  def snap(n):
   if out and w==390:page.screenshot(path=str(out/('BEREIT_v159_'+n+'.png')))
  ck(page.locator('#nav button').count()==6,'six navigation buttons')
  ck(page.locator('#slib [data-v157^="brief:"]').count()==3,'daily recommendation and two scenarios')
  ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no horizontal overflow')
  snap('Lernen');page.locator('#slib [data-v157^="brief:"]').first.click();ck(page.locator('#v157-learnpanel').is_visible(),'briefing');snap('Briefing');page.locator('[data-v157^="begin:"]').click();ck(page.locator('#srun').is_visible(),'scenario starts');page.locator('#sopt button').first.click();ck(page.locator('#sconf').is_visible(),'confidence before feedback');page.locator('#sconf [data-conf="3"]').click();ck(page.locator('#sfb').is_visible(),'feedback');snap('Entscheidung');page.locator('[data-v157="pause"]').click();page.locator('[data-v157="resume"]').click();ck(page.locator('#sfb').is_visible(),'pause/resume retains feedback');
  for _ in range(15):
   if page.locator('#send').is_visible():break
   if page.locator('#snx').is_visible():page.locator('#snx').click()
   else:page.locator('#sopt button').first.click();page.locator('#sconf [data-conf="3"]').click()
  ck(page.locator('#send').is_visible(),'debrief');snap('Debrief');page.locator('#shome').click();page.locator('[data-v157="profile"]').first.click();ck('3 / 3' in page.locator('#v157-learnpanel').inner_text(),'profile reflects attempted questions');snap('Profil');page.locator('[data-v157="dashboard"]').click();page.locator('#slib [data-v157="plan"]').click();ck('Smart Review' in page.locator('#v157-learnpanel').inner_text(),'review plan');page.locator('[data-v157="dashboard"]').click();page.locator('#nav [data-tab="v157-net"]').click();ck(page.locator('#v157-net [data-v157^="net:"]').count()==7,'seven network modules');snap('Netzwerk');
  for key in ['memory','prevent','readiness','simulator','connect','field','human']:
   page.locator(f'[data-v157="net:{key}"]').click();ck('In Planung' in page.locator('#v157-net').inner_text(),'module '+key);page.locator('[data-v157="netroot"]').click()
  ck(not errors,'no JavaScript page errors');c.close()
 b.close()
