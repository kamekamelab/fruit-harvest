import os,threading,functools,hashlib,json,sys
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright, expect
root=Path(__file__).resolve().parent
if root.name=='tools':root=root.parent/'dist'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
handler=functools.partial(Quiet,directory=str(root))
server=ThreadingHTTPServer(('127.0.0.1',0),handler)
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
def fresh(wh):
 ctx=b.new_context(viewport=dict(zip(('width','height'),wh)),has_touch=True,is_mobile=True,accept_downloads=True,reduced_motion='reduce',device_scale_factor=1)
 p=ctx.new_page();p.set_default_timeout(25000);errs=[];req=[]
 p.on('pageerror',lambda e:errs.append(str(e)))
 p.on('request',lambda r:req.append(r.url[:130]))
 return ctx,p,errs,req
def boot(p,url):
 p.goto(url,wait_until='domcontentloaded');expect(p.locator('#startButton')).to_be_enabled(timeout=22000)
def fits(el,wh):
 box=el.bounding_box()
 if not box:return False,box
 return all(box[axis]>=-1 and box[axis]+box[dim]<=size+1 for axis,dim,size in [('x','width',wh[0]),('y','height',wh[1])]),{k:round(v,1) for k,v in box.items()}
def play(p,wh,lab):
 start=p.locator('#startButton')
 ok,box=fits(start,wh)
 print(lab,'START',ok,box,flush=True)
 assert ok
 start.tap(); expect(p.locator('#gameView')).to_be_visible()
 dice=p.locator('[data-game-action=roll]').first
 p.wait_for_timeout(900)
 ok,box=fits(dice,wh)
 print(lab,'DICE',ok,box,flush=True)
 if os.environ.get('CAPTURE'):p.screenshot(path=str(root/(lab+'.png')))
 assert ok
 # A crow immediately passes the turn; the normal dice prompt may already be back.
 p.evaluate("""() => {
  const tip=document.querySelector('#harvestInstruction');
  window.auditRoll=false;
  new MutationObserver(()=>{if(tip.textContent.includes('さいころを ふっています'))window.auditRoll=true;})
   .observe(tip,{subtree:true,childList:true,characterData:true});
 }""")
 p.touchscreen.tap(round(box['x']+box['width']/2),round(box['y']+box['height']/2))
 p.wait_for_timeout(420)
 p.wait_for_function("""()=>window.auditRoll||!document.querySelector('#turnHandoff').hidden||!document.querySelector('#harvestInstruction').textContent.includes('さいころに タッチ')""",timeout=5000)
 print('roll or handoff',p.evaluate("""()=>[window.auditRoll,!document.querySelector('#turnHandoff').hidden,document.querySelector('#harvestInstruction').textContent]"""),flush=True)
 print('After tap:', p.locator('#gameView').inner_text()[:130].replace('\n','|'),flush=True)
def privacy(p,demo):
 assert p.locator('#switchButtonSetting').input_value()=='left'
 if demo:
  assert p.locator('input[type=file],#saveSettings,#loadSettings,#keepRoster,#clearRoster').count()==0
  assert p.locator('#participants input[type=text]').evaluate_all('(xs)=>xs.every(x=>x.readOnly) && xs.map(x=>x.value).join()==="1ばん,2ばん,3ばん"')
  assert p.evaluate('typeof FruitHarvest.data.save')=='undefined'
 else:
  assert p.locator('#keepRoster').count()==1 and not p.locator('#keepRoster').is_checked()
  assert p.locator('#saveSettings').count()==1 and p.locator('#clearRoster').count()==1
def checksum(data):return hashlib.sha256(data).hexdigest()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--enable-unsafe-swiftshader','--use-gl=angle','--use-angle=swiftshader','--disable-dev-shm-usage'])
 for demo in (False,True):
  route='training-demo/' if demo else ''
  file=root/'standalone'/route/'index.html'; hosted=base+'/hosted/'+route
  ctx,p,errs,req=fresh((390,844));p.goto(hosted+'?download=1')
  with p.expect_download(timeout=10000) as dl:p.locator('#status a').click(timeout=10000)
  assert checksum(Path(dl.value.path()).read_bytes())==checksum(file.read_bytes()) and not errs
  print('Offline file OK',dl.value.suggested_filename,checksum(file.read_bytes()),flush=True)
  ctx.close()
  for wh,url,which in [((390,844),hosted,'hosted-portrait'),((844,390),hosted,'hosted-landscape'),((390,844),file.as_uri(),'offline')]:
   lab=('demo' if demo else 'main')+'-'+which
   ctx,p,errs,req=fresh(wh)
   if which=='offline':ctx.set_offline(True)
   try:
    boot(p,url); privacy(p,demo); play(p,wh,lab);assert not errs
    assert all(x.startswith((base,'file://','blob:','data:')) for x in req),req
    if which!='offline' and demo: assert p.evaluate('async()=> (await indexedDB.databases()).length')==0
    print(lab,'OK',req[:6],flush=True)
   except Exception as e:
    print(lab,'FAIL',e,errs,req[:7],flush=True)
    if os.environ.get('CAPTURE'):p.screenshot(path=str(root/(lab+'-fail.png')))
    raise
   finally:ctx.close()
 b.close()
server.shutdown()
