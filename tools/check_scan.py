"""Actual entrypoint tests for the public scan mode; fictitious numbered participants only."""
import functools,hashlib,os,threading
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright,expect
root=Path(__file__).resolve().parent.parent/'dist'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
def check(b,demo,side,route):
 ctx=b.new_context(viewport={'width':1280,'height':800},reduced_motion='reduce',accept_downloads=True)
 p=ctx.new_page();p.set_default_timeout(25000);errors=[];req=[]
 p.on('pageerror',lambda x:(errors.append(str(x)),print('PAGEERROR',x,flush=True)));p.on('console',lambda x:print('ERROR',x.text[:500],flush=True) if x.type=='error' else None);p.on('request',lambda x:req.append(x.url))
 url=base+'/hosted/'+('training-demo/' if demo else '')
 # Force deterministic basket rolls using the browser crypto interface; not distributed.
 p.add_init_script("Crypto.prototype.getRandomValues=function(a){a.fill(4);return a;}")
 if route=='offline':
  p.goto(url+'?download=1')
  with p.expect_download() as d:p.locator('#status a').click()
  raw=Path(d.value.path()).read_bytes();expected=root/'standalone'/('training-demo/index.html' if demo else 'index.html')
  assert hashlib.sha256(raw).digest()==hashlib.sha256(expected.read_bytes()).digest()
  ctx.set_offline(True);p.goto(expected.as_uri())
 else:p.goto(url)
 expect(p.locator('#startButton')).to_be_enabled(timeout=35000)
 if not demo:
  # If no photos or names entered, use anonymous animal avatars.
  p.locator('#fhHomeSettings').click();p.locator('#openIndividuals').click()
  for select in p.locator('select[id^=person-animal-]').all():select.select_option('🐰')
 mode=p.locator('#person-mode-0')
 mode.select_option('switch');expect(p.locator('#person-scan-0')).to_have_value('scan')
 p.locator('#person-scan-ms-0').select_option('1500')
 if side=='right' and not demo:p.locator('#optionsSwitchButton').select_option('right')
 if p.locator('#optionsDialog').is_visible():p.locator('#optionsDialog [data-close]').click()
 expect(p.locator('#startButton')).to_be_enabled(timeout=35000)
 p.locator('#startButton').click();expect(p.locator('#gameView')).to_be_visible()
 if demo and side=='right':
  p.locator('#optionsButton').click();p.locator('#teacherButton').click();p.locator('#switchButtonSetting').select_option('right');p.locator('#teacherDialog [data-close]').first.click()
 p.wait_for_timeout(1100)
 # Dice and handoff actions are discrete; no automatic marker.
 assert p.locator('.fruit-target.switch-candidate').count()==0
 surface=p.locator('#gameView');box=surface.bounding_box()
 def press():
  if side=='keyboard':p.keyboard.press('Space')
  else:p.mouse.click(box['x']+12,box['y']+12,button=side)
 press()
 highlight=p.locator('.fruit-target.switch-candidate')
 expect(highlight).to_have_count(1)
 first=highlight.get_attribute('data-id')
 p.wait_for_function('v=>document.querySelector(".switch-candidate")?.dataset.id!==v',arg=first)
 second=highlight.get_attribute('data-id');assert second!=first
 assert p.locator('#harvestCount').inner_text()=='0'
 # Pause while options are open and no hidden candidate advances.
 p.locator('#optionsButton').click();expect(p.locator('#optionsDialog')).to_be_visible()
 p.wait_for_timeout(1900);assert highlight.count()==0
 p.locator('#optionsDialog [data-close]').click();expect(highlight).to_have_count(1)
 # Wait until gate's release debounce is clear. Press exactly one switch signal.
 p.wait_for_timeout(500);picked=highlight.get_attribute('data-id');press()
 expect(p.locator('#harvestCount')).to_have_text('1')
 expect(p.locator(f'.fruit-target[data-id="{picked}"]')).to_be_hidden()
 # No second harvest triggered without another explicit signal.
 p.wait_for_timeout(1700);expect(p.locator('#harvestCount')).to_have_text('1')
 if demo:assert p.locator('input[type=file]').count()==0
 assert not errors,errors
 assert all(x.startswith((base,'file://','blob:','data:')) for x in req),req
 print(demo,side,route,'PASS',flush=True);ctx.close()
with sync_playwright() as pw:
 expect.set_options(timeout=25000)
 b=pw.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage','--no-sandbox'])
 for demo in (False,True):
  for side,route in [('left','hosted'),('right','hosted'),('keyboard','offline')]:
   if os.environ.get('ONLY_DEMO') and (not demo or side=='left'):continue
   check(b,demo,side,route)
 b.close()
server.shutdown()
