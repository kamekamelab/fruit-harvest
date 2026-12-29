"""Assemble the classroom and training release from a fixed v1.8.0 artifact.
Usage: python build.py [path/to/upstream/index.html] (Python 3.10 or later)
"""
from pathlib import Path
import sys, difflib, json, hashlib
if not __debug__:raise RuntimeError('Run without -O to enable release checks.')
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'dist'
import patch_controls, patch_privacy, patch_scan
VERSION="1.8.3"
ORIGIN='660cfc1b2bdd763967180ee894e0618ab103e3dc9a3ec45186ff9bd89257cf9f'
BASE_PATH='assets/base-v1.8.0.txt'
def hash_(b):return hashlib.sha256(b).hexdigest()
def rep(s,a,b):
 if s.count(a)!=1:raise ValueError(a)
 return s.replace(a,b)
def block(s,a,b,c=''):
 i=s.index(a); j=s.index(b,i+len(a));return s[:i]+c+s[j:]
def demo(s):
 s=rep(s,'<title>くだもの収穫 · Fruit Harvest</title>','<title>くだもの収穫｜研修用サンプル</title>')
 s=rep(s,'<p class="eyebrow">協力ゲーム</p>','<p class="eyebrow">生成AI研修 ｜ サンプル</p>')
 s=rep(s,'参加者と難易度を設定して、ゲームを始めます。','森か畑をえらんで、あそんでみましょう。')
 s=rep(s,'名前と写真が、さいころをふるときに出ます。写真はなくてもあそべます。','サンプル用の番号であそびます。')
 s=rep(s,'Array.from({length:4},(_,i)=>({name:(i+1)+"ばん",photo:null,inputMode:"direct",harvestMode:"touch"})),sound:true','Array.from({length:3},(_,i)=>({name:(i+1)+"ばん",photo:null,inputMode:"direct",harvestMode:"touch"})),sound:false')
 s=rep(s,'id="peopleCount" class="count-badge">4人','id="peopleCount" class="count-badge">3人')
 s=block(s,'<div class="file-actions">','</p></section>','<p class="privacy-note">研修用サンプルです。写真や設定ファイルは使いません。設定や途中経過は保存されません。')
 s=rep(s,'名前と写真を見て、じゅんばんにあそびます。','番号を見て、じゅんばんにあそびます。')
 s=rep(s,'手番が変わると次の人の名前と写真を中央に表示します。','手番が変わると次の人の番号を中央に表示します。')
 s=block(s,'このHTMLはインターネット接続なしで動きます。','</p></details>','このサンプルは、開き直すと初期状態に戻ります。')
 s=block(s,'  function parse(text) {','  function resumeAfterRemoval(')
 s=block(s,'  async function image(file) {','\n})();','  FH.data=Object.freeze({defaults,validate,resumeAfterRemoval,resumeAfterReorder});')
 s=block(s,'  function remember(immediate=false,storedSettings=null) {','  function rememberName(person)','  async function remember(){}\n')
 s=block(s,'      const photoButton=el("button","photo-button")','      const field=el("div","participant-field")','''      const photoButton=el("span","photo-button"),photo=el("span","avatar");
      avatar(photo,person,index);photoButton.append(photo);
''')
 s=block(s,'      input.addEventListener("input",()=>{person.name=','      field.append(label,input);','      input.readOnly=true;label.textContent="番号";\n')
 s=block(s,'      if(person.photo){const removePhoto=','      const remove=el("button","icon-button close-button remove-person")')
 s=rep(s,'row.append(number,photoButton,photoInput,field,remove)','row.append(number,photoButton,field,remove)')
 s=block(s,'    $("saveSettings").addEventListener','    $("fullscreenButton").addEventListener')
 s=rep(s,'    const local=FH.data.load().catch(()=>null);','')
 s=block(s,'      const saved=await Promise.race([local','      applyEnvironment();participantsUI();preferences();$("resumeBanner")')
 s=s.replace('名前・写真・むずかしさを確認して、はじめましょう。','あそぶ場所をえらんだら、ゲームをはじめましょう。')
 # Allocate a unique number after deletion/reordering.
 s=rep(s,'name:(settings.participants.length+1)+"ばん"','name:Array.from({length:12},(_,i)=>(i+1)+"ばん").find(n=>!settings.participants.some(p=>p.name===n))')
 for k in ['indexedDB','localStorage','sessionStorage','saveSettings','settingsFile','loadSettings','photoInput','type="file"','.download=','FH.data.save','FH.data.load','FH.data.parse','FH.data.serialize']:
  assert k not in s,k
 return s

def sample_names(s):
 # Touch only the training version, never the classroom roster. Extra seats use numbers rather than inventing names.
 return (rep(rep(rep(rep(rep(rep(s,
  'Array.from({length:3},(_,i)=>({name:(i+1)+"ばん",photo:null', '["ばんり","かい","しおん"].map(name=>({name,photo:null'),
  'name:Array.from({length:12},(_,i)=>(i+1)+"ばん").find(', 'name:["ばんり","かい","しおん",...Array.from({length:9},(_,i)=>(i+4)+"ばん")].find('),
  'サンプル用の番号であそびます。','見本の３人であそびます。'),
  '番号を見て、じゅんばんにあそびます。','名前を見て、じゅんばんにあそびます。'),
  '次の人の番号を中央に表示します。','次の人の名前を中央に表示します。'),
  'label.textContent="番号"','label.textContent="名前"'))

def main(s):
 s=patch_privacy.patch(s)
 s=s.replace('名前・写真は、この端末だけで使います。外部には送信しません。写真や参加者をはずすと、つづきのゲームにも今の参加者一覧が反映されます。保存済みの設定ファイルは変わりません。写真や名前を含むファイルは、必要に応じて別に削除してください。','名前・写真を外部に送信しません。設定ファイルは暗号化されないため、保存先と取り扱いにご注意ください。')
 s=s.replace('このHTMLはインターネット接続なしで動きます。別の端末で使うときは「設定をファイルに保存」を使ってください。端末内の自動保存はブラウザやファイルの場所によって引き継がれないため、設定ファイルの保存をおすすめします。','名前・写真と途中経過の自動保存は最初はオフです。自動保存をオンにすると同じブラウザで次回も使えます。ほかの端末で使うときは「設定をファイルに保存」で書き出してください。ファイルは暗号化されません。')
 return s
def edits(base,target):
 a=base.splitlines(keepends=True); b=target.splitlines(keepends=True)
 offsets=[0]
 for line in a:offsets.append(offsets[-1]+len(line))
 out=[]
 for tag,i,j,k,l in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
  if tag=='equal':continue
  old=b''.join(a[i:j]); new=b''.join(b[k:l])
  # Trim matching prefixes/suffixes without splitting UTF-8 sequences.
  old=old.decode();new=new.decode();p=t=0
  while p<min(len(old),len(new)) and old[p]==new[p]:p+=1
  while t<min(len(old),len(new))-p and old[-1-t]==new[-1-t]:t+=1
  out.append([offsets[i]+len(old[:p].encode()),offsets[j]-len(old[len(old)-t:].encode()),new[p:len(new)-t]])
 cursor=0; chunks=[]
 for start,stop,sub in out: chunks.extend((base[cursor:start],sub.encode()));cursor=stop
 assert b''.join(chunks+[base[cursor:]])==target
 return out
def loader(base,target,training):
 meta=json.dumps(dict(source=('../' if training else './')+BASE_PATH,base=hash_(base),target=hash_(target),filename='fruit-harvest'+('-sample' if training else '')+'-'+VERSION+'.html',edits=edits(base,target)),ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')
 return (HERE/'loader.template').read_text().replace('__META__',meta).replace('__TITLE__','くだもの収穫'+('｜研修用サンプル' if training else '')).encode()
def write(path,b):
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
def build():
 source=Path(sys.argv[1]) if len(sys.argv)>1 else HERE.parent/BASE_PATH
 base=source.read_bytes();assert hash_(base)==ORIGIN
 previousMain=patch_scan.restore(base,'main')
 previousDemo=patch_scan.restore(base,'demo')
 mainHTML=patch_scan.patch(previousMain).encode()
 demoHTML=sample_names(patch_scan.patch(previousDemo,True,previousMain)).encode()
 write(OUT/'hosted'/BASE_PATH,base)
 for demoFlag,target in [(False,mainHTML),(True,demoHTML)]:
  entry='training-demo/index.html' if demoFlag else 'index.html'
  wrapper=loader(base,target,demoFlag)
  assert len(wrapper)<180000
  print(entry,len(wrapper),hash_(target))
  write(OUT/'standalone'/entry,target)
  write(OUT/'hosted'/entry,wrapper)
 manifest=dict(applicationId='FruitHarvest',displayName='くだもの収穫',version=VERSION,entrypoint='index.html',download='https://kamekamelab.github.io/fruit-harvest/?download=1',artifactSha256=hash_(mainHTML),trainingDemoSha256=hash_(demoHTML),trainingDemoEntrypointSha256=hash_((OUT/'hosted/training-demo/index.html').read_bytes()),previousRelease='https://github.com/kamekamelab/fruit-harvest/releases/tag/v1.8.0',entrypointSha256=hash_((OUT/'hosted/index.html').read_bytes()),baseSha256=ORIGIN)
 write(OUT/'hosted/release-manifest.json',(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n').encode())
if __name__=='__main__':build()
