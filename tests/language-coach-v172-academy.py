from pathlib import Path
import sys,json,re
from playwright.sync_api import sync_playwright
r=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve(); out=Path(sys.argv[2]) if len(sys.argv)>2 else None
h=(r/'index.html').read_text(); data=json.loads((r/'data/language-coach-v172.json').read_text()); terms=json.loads(re.search(r'var T=(\[\[.*?\]\]);\nvar DICT_GROUPS',h).group(1)); by={t[0]:t for t in terms}; paths=data['academy']; lab=json.loads((r/'data/sprachlabor-v171.json').read_text()); dialogs={d['id']:d for d in data['dialogues']}
assert len(terms)==len(by)==596 and len(data['entries'])==174 and sum(bool(v['image']) for v in data['entries'].values())==35
assert len(paths)==3 and sum(len(p['lessons']) for p in paths)==9
for p in paths:
 for l in p['lessons']:
  if l['kind']=='words':assert all(k in by for k in l['terms'])
  elif l['kind']=='dialog':assert l['id'] in dialogs
  else:assert set(l['ids'])<=set(q['id'] for q in lab[l['kind']])
print('PASS content counts and all curriculum references',flush=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 for w,theme in [(320,'dark'),(390,'dark'),(430,'light')]:
  ctx=b.new_context(viewport={'width':w,'height':844},color_scheme=theme,service_workers='block'); pg=ctx.new_page(); errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
  def load(seed=None):
   mock='<script>Object.defineProperty(window,"localStorage",{configurable:true,value:(()=>{let m='+json.dumps(seed or {})+';return {getItem:k=>m[k]??null,setItem:(k,v)=>m[k]=String(v),removeItem:k=>delete m[k]}})()});localStorage.setItem("bereit_lang","de");</script>'
   pg.set_content(mock+h,wait_until='domcontentloaded');pg.evaluate('setMode("helfer");show("dict")')
  def c(ok,name):assert ok,(w,name,errs);print('PASS',w,name,flush=True)
  def mode(m):pg.locator('[data-lc167-mode="'+m+'"]').click()
  def level(l):pg.locator('[data-academy-level="'+l+'"]').click()
  def lesson(i):pg.locator('[data-academy-lesson="'+str(i)+'"]').click()
  load();mode('academy'); c(pg.locator('[data-academy-level]').count()==3,'three levels'); c(pg.locator('[data-academy-lesson]').count()==3,'three basic lessons');c(pg.locator('#lc167-browse').is_hidden(),'dictionary hidden');c('0 / 18' in pg.locator('.lc172-hero').inner_text(),'new user no invented progress');c('keine GER-Einstufung' in pg.locator('.lc172-hero').inner_text(),'level caveat')
  if w==390 and out: pg.locator('#lc172-academy').scroll_into_view_if_needed();pg.screenshot(path=str(out/'BEREIT_v172_Akademie.png'))
  lesson(0);c('1 / 8' in pg.locator('#lc167-train').inner_text(),'targeted vocabulary');pg.locator('[data-lc167-opt]').filter(has_text=re.compile('^Motorsäge$')).click();c('Richtig' in pg.locator('#lc167-train').inner_text(),'vocabulary scored');mode('academy');c('1 / 18' in pg.locator('.lc172-hero').inner_text(),'shared record progress');lesson(1);c('1 / 8' in pg.locator('#lc171-lab').inner_text(),'targeted cloze');q=pg.locator('#lc171-lab h3').inner_text(); ans=next(x['answer'] for x in lab['cloze'] if x['question']==q);pg.locator('#lc171-input').fill(ans);pg.locator('[data-lab-act="check"]').click();mode('academy');c('2 / 18' in pg.locator('.lc172-hero').inner_text(),'cloze counted separately');lesson(2);c('Beim Ausbildungsdienst' in pg.locator('#lc169-practice').inner_text(),'targeted dialogue');mode('academy');level('intermediate');c('Im Team kommunizieren' in pg.locator('.lc172-hero').inner_text(),'intermediate path');lesson(1);c('1 / 8' in pg.locator('#lc171-lab').inner_text(),'targeted sentence set');mode('academy');level('advanced');c('Fachsprache vertiefen' in pg.locator('.lc172-hero').inner_text(),'advanced path');lesson(1);c('Dokumentation verstehen' in pg.locator('#lc169-practice').inner_text(),'advanced dialogue');mode('academy');level('basic');c('2 / 18' in pg.locator('.lc172-hero').inner_text(),'path progress preserved');saved=pg.evaluate('localStorage.getItem("bereit_language_v168")');pg.goto('about:blank');load({'bereit_language_v168':saved});mode('academy');c('2 / 18' in pg.locator('.lc172-hero').inner_text(),'progress survives simulated reload');c(pg.evaluate('document.documentElement.scrollWidth<=innerWidth'),'no horizontal overflow');c(not errs,'no page errors');ctx.close()
 b.close()
