from pathlib import Path
import sys,json,mimetypes,base64
from playwright.sync_api import sync_playwright
r=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve(); out=Path(sys.argv[2]) if len(sys.argv)>2 else None
d=json.loads((r/'data/sprachlabor-v171.json').read_text()); assert len(d['cloze'])==12 and len(d['sentence'])==12 and len(d['describe'])==6 and len(d['speak'])==8
print('PASS 38 exercise data records',flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,theme in [(320,'dark'),(390,'dark'),(430,'light')]:
  ctx=b.new_context(viewport={'width':w,'height':844},color_scheme=theme,service_workers='block');pg=ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  fixture=(r/'index.html').read_text()
  for item in d['describe']:
   path=item['image'];uri='data:'+mimetypes.guess_type(path)[0]+';base64,'+base64.b64encode((r/path).read_bytes()).decode();fixture=fixture.replace(json.dumps(path),json.dumps(uri))
  def load(seed=None):
   mock='<script>Object.defineProperty(window,"localStorage",{configurable:true,value:(()=>{let m='+json.dumps(seed or {})+';return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})()});localStorage.setItem("bereit_lang","de");</script>'
   pg.set_content(mock+fixture,wait_until='domcontentloaded');pg.evaluate('setMode("helfer");show("dict")')
  load()
  def c(x,n):assert x,(w,n,errs);print('PASS',w,n,flush=True)
  def mode(x):pg.locator('[data-lc167-mode="'+x+'"]').click()
  def act(x):pg.locator('#lc171-lab [data-lab-act="'+x+'"]').click()
  def start(k):pg.locator('[data-lab-start="'+k+'"]').click()
  mode('lab');c(pg.locator('[data-lab-start]').count()==4,'four lab modes');c(pg.locator('#lc167-browse').is_hidden(),'dictionary hidden');c('596' in pg.locator('.d166-stats').inner_text(),'correct dictionary count')
  if w==390 and out:pg.locator('#lc171-lab').scroll_into_view_if_needed();pg.screenshot(path=str(out/'BEREIT_v172_Sprachlabor.png'))
  start('cloze');c('___' in pg.locator('#lc171-lab h3').inner_text(),'cloze blank');pg.locator('#lc171-input').fill(d['cloze'][0]['answer']);act('check');c('Richtig' in pg.locator('#lc171-lab .lc169-feedback').inner_text(),'correct cloze');c(pg.evaluate('JSON.parse(localStorage.getItem("bereit_language_v168")).activities["cloze:c00"].correct===1'),'cloze stored');
  if w==390 and out:pg.locator('#lc171-lab').scroll_into_view_if_needed();pg.screenshot(path=str(out/'BEREIT_v172_Lueckentext.png'))
  act('next');pg.locator('#lc171-input').fill('unpassend');act('check');c(pg.evaluate('JSON.parse(localStorage.getItem("bereit_language_v168")).activities["cloze:c01"].lastOk===false'),'incorrect due');act('home');pg.locator('#lc171-order').select_option('due');start('cloze');c('1 / 1' in pg.locator('#lc171-lab .lc169-head').inner_text(),'due only');act('home');start('sentence');
  words=d['sentence'][0]['example']['de'].rstrip('.').split();
  for word in words:pg.locator('[data-lab-word]:enabled').filter(has_text=__import__('re').compile('^'+__import__('re').escape(word)+'$')).first.click()
  if w==390 and out:pg.locator('#lc171-lab').scroll_into_view_if_needed();pg.screenshot(path=str(out/'BEREIT_v172_Satzbau.png'))
  act('check');c('Richtig' in pg.locator('#lc171-lab .lc169-feedback').inner_text(),'sentence correct');c(pg.evaluate('JSON.parse(localStorage.getItem("bereit_language_v168")).activities["sentence:s00"].correct===1'),'sentence separate record');act('home');start('describe');pg.wait_for_function('document.querySelector("#lc171-lab img")?.naturalWidth>0');c('KI-Illustration' in pg.locator('#lc171-lab').inner_text(),'picture provenance');pg.locator('#lc171-free').fill('Das ist eine Motorsäge.');act('check');c('Keine automatische Bewertung' in pg.locator('#lc171-lab').inner_text(),'description self comparison');c(pg.evaluate('!Object.keys(JSON.parse(localStorage.getItem("bereit_language_v168")).activities).some(k=>k.startsWith("describe:"))'),'description not scored');act('home');start('speak');c('nicht hochgeladen' in pg.locator('#lc171-lab').inner_text(),'recording privacy notice');
  pg.evaluate('''()=>{Object.defineProperty(navigator,'mediaDevices',{configurable:true,value:{getUserMedia:()=>Promise.reject(new Error('denied'))}})}''');act('mic');pg.wait_for_function('document.querySelector("#lc171-mic-status").textContent.includes("nicht verfügbar")');c(True,'microphone denial fallback');act('check');c('Keine automatische Bewertung' in pg.locator('#lc171-lab').inner_text(),'speaking not scored');
  mode('profile');c('Lückentext' in pg.locator('#lc171-lab').inner_text() and 'Satzbau' in pg.locator('#lc171-lab').inner_text(),'profile separate skills');c(pg.evaluate('''()=>{const o=JSON.parse(BKV.bereit_language_v168(localStorage.getItem('bereit_language_v168')).v);return o.activities['cloze:c00'].correct===1&&o.activities['sentence:s00'].correct===1}'''),'backup accepts new types');saved=pg.evaluate('localStorage.getItem("bereit_language_v168")');pg.goto('about:blank');load({'bereit_language_v168':saved});mode('profile');c('1 / 2 Antworten richtig' in pg.locator('#lc171-lab').inner_text(),'stored records restored in simulated reload');c(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no horizontal overflow');c(not errs,'no runtime errors');ctx.close()
 b.close()
