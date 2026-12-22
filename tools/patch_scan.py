"""Promote single-switch choice scanning in both v1.8.2 release variants."""
from pathlib import Path
import json,hashlib,re
HERE=Path(__file__).resolve().parent
def restore(base,variant):
 m=json.loads((HERE/f'v1.8.2-{variant}.json').read_text())
 assert hashlib.sha256(base).hexdigest()==m['base']
 chunks=[];cursor=0
 for start,end,sub in m['edits']:
  chunks.extend((base[cursor:start],sub.encode()));cursor=end
 target=b''.join(chunks+[base[cursor:]])
 assert hashlib.sha256(target).hexdigest()==m['target']
 return target.decode()
def patch(s,demo=False,main=None):
 def rep(a,b):
  nonlocal s
  assert s.count(a)==1,(a[:120],s.count(a))
  s=s.replace(a,b,1)
 if demo:
  rep('harvestMode:p.harvestMode||"touch"};', 'harvestMode:p.harvestMode||"touch",scanMode:p.scanMode==="teacher"?"teacher":"scan",scanMs:[1500,2200,3000,4500].includes(p.scanMs)?p.scanMs:2200};')
  rep('    direct:(action,id)=>FH.switchAccess.direct(game,settings.participants,action,id),','    direct:(action,id)=>scanModeActive()&&action==="pick"?null:FH.switchAccess.direct(game,settings.participants,action,id),')
  start=main.index('      const scanControls='); end=main.index('      const takingLabel=',start)
  rep('      const takingLabel=',main[start:end]+'      const takingLabel=')
  start=main.index('  let scanTimer=null'); end=main.index('  function render() {',start)
  rep('  function render() {',main[start:end]+'  function render() {')
  rep('    if(switchTurn!==game.turnNumber){switchTurn=game.turnNumber;switchCandidate=null;}','    if(switchTurn!==game.turnNumber){scanStop();switchTurn=game.turnNumber;switchCandidate=null;}\n    if(scanModeActive()&&phase!=="harvest")scanStop();')
  rep('      else if(phase==="harvest")guide.textContent=switchCandidate?', '      else if(phase==="harvest"&&scanModeActive())guide.textContent=switchCandidate?"ひかっている 作物を とる\\nスイッチを 1回":"つぎに ひかる 作物を みよう";\n      else if(phase==="harvest")guide.textContent=switchCandidate?')
  rep('  function allow(){if(canAct())gate.open();else gate.block();}','  function allow(){if(canAct()){gate.open();requestScan();}else{gate.block();scanStop();}}')
  rep('      if(!game.remaining.includes(id))return;', '      if(!game.remaining.includes(id))return;\n      scanStop();')
  rep('dispatch({type:"FINISH_PICK"});gate.open(0,0);','dispatch({type:"FINISH_PICK"});gate.open(0,0);requestScan();')
  s=s.replace('generation++;pauseGameplay(false);','scanStop();generation++;pauseGameplay(false);')
  rep('gate.block();$(id).showModal();','gate.block();scanStop();$(id).showModal();')
  rep('      settings.participants[game.turnIndex].inputMode=','      scanStop();settings.participants[game.turnIndex].inputMode=')
  rep('    $("fullscreenButton").addEventListener("click"', '    document.addEventListener("visibilitychange",()=>{if(document.hidden)scanStop();else if(canAct())requestScan()});\n    $("fullscreenButton").addEventListener("click"')
 # Keep explicitly saved teacher assistance; absent fields mean standard learner scanning.
 s=s.replace('scanMode==="scan"?"scan":"teacher"','scanMode==="teacher"?"teacher":"scan"').replace('assist==="scan"?"scan":"teacher"','assist==="teacher"?"teacher":"scan"')
 rep('["teacher","先生がえらぶ"],["scan","光ったものを本人がえらぶ"]','["scan","自分でえらぶ（自動）"],["teacher","先生が候補をえらぶ"]')
 rep('person?.inputMode==="switch"&&person.scanMode==="scan"','person?.inputMode==="switch"&&person.scanMode!=="teacher"')
 rep('  function purpose(mode){return mode==="switch"?"ねらい：先生とどれを取るか確認し、候補をタッチしてから自分でスイッチを押して操作する。押せたことと、自分で果物を選べたことは分けて見取ります。"', '  function purpose(mode){return mode==="switch"?"ねらい：作物の候補を確認し、自分でスイッチを押してえらぶ。必要に応じて先生が候補を示せます。"')
 # Strong outlines and explicit instruction; don't alter game art or rules.
 rep('.fruit-target.switch-candidate{border-color:var(--ink);outline:3px solid #fff3cf;', '.fruit-target.switch-candidate{border-color:var(--ink);outline:4px solid #225f9d;')
 s=s.replace('スイッチでは先生と相談して候補を選ぶため、押せたことと自分で選べたことは分けて見取ります。','スイッチは作物が順番に光る自動選択が標準です。光っている作物のところで一度押すと、自分で選べます。')
 s=s.replace('1個の出目でもかごでも、本人の希望を確認して先生が作物をタッチ、またはスイッチと反対のボタンで候補にし、本人のスイッチで収穫します。','個別設定で光る間隔を調整できます。先生が候補を選ぶ方法も残してあります。')
 s=s.replace('先生が作物を選ぶにはタッチ、キーボード、またはスイッチと反対のマウスボタンを使います。','自動選択では光ったところでスイッチを押します。先生が候補を選ぶ設定の場合は、タッチか反対のマウスボタンを使います。')
 # Space and Enter are switch signals, not another way to commit a non-highlighted choice.
 rep('      if(!inPlay(event.target)||event.target.closest("[data-native]")||!["Enter"," "].includes(event.key))return;\n      const button=actionFor(event.target);if(!button)return;',
 '''      if(!["Enter"," "].includes(event.key)||event.altKey||event.metaKey||event.ctrlKey)return;
      const switchEnabled=(options.switchButton?.()??-1)>=0&&!root.hidden&&!document.querySelector("dialog[open]");
      if(switchEnabled&&!event.target.closest?.("[data-native],input,select,textarea,a,[contenteditable]")&&
         (!event.target.closest?.("button")||inPlay(event.target))){
        event.preventDefault();if(gate.keyDown(event.repeat)){const action=options.secondary?.();if(action)onAction(action.action,action.id);}return;
      }
      if(!inPlay(event.target)||event.target.closest?.("[data-native]"))return;
      const button=actionFor(event.target);if(!button)return;''')
 # When a round ends/restarts do not leave old delayed callbacks alive.
 if not demo: s=s.replace('generation++;pauseGameplay(false);','scanStop();generation++;pauseGameplay(false);')
 # Candidate paint is the only auto-scan action. Multiple cycles do not mutate progress.
 # Existing v1.8.2 code called render and rewrote the order/avatars each tick; instead update
 # only marker and guide, using small helper and clear same in stop.
 start=s.index('  let scanTimer=null');end=s.index('  function render() {',start)
 s=s[:start]+'''  let scanTimer=null,scanIndex=-1;
  function scanModeActive(){
    const person=game&&settings.participants[game.turnIndex];
    return person?.inputMode==="switch"&&person.scanMode!=="teacher";
  }
  function paintScan(){
    for(const [id,node] of buttons)node.classList.toggle("switch-candidate",id===switchCandidate&&!node.hidden);
    const text=switchCandidate?"ひかっている 作物を とる\\nスイッチを 1回":"つぎに ひかる 作物を みよう";
    $("switchGuide").textContent=text;$("statusLine").textContent=text;
  }
  function scanStop(){
    clearTimeout(scanTimer);scanTimer=null;scanIndex=-1;
    if(scanModeActive()){switchCandidate=null;for(const node of buttons.values())node.classList.remove("switch-candidate");}
  }
  function requestScan(first=true){
    if(!scanModeActive()||game.phase!=="harvest"||!canAct()||document.hidden||gate.busy||!$("turnHandoff").hidden){scanStop();return;}
    if(scanTimer!==null)return;
    const player=settings.participants[game.turnIndex],turn=game.turnNumber,ticket=generation;
    const pace=[1500,2200,3000,4500].includes(player.scanMs)?player.scanMs:2200;
    scanTimer=setTimeout(()=>{
      scanTimer=null;
      if(!game||ticket!==generation||turn!==game.turnNumber||game.phase!=="harvest"||!canAct()||document.hidden||gate.busy||!scanModeActive()||!$("turnHandoff").hidden){scanStop();return;}
      const options=game.remaining.filter(id=>game.face==="basket"||M.typeOf(id)===game.face);
      if(!options.length){scanStop();return;}
      scanIndex=(scanIndex+1)%options.length;switchCandidate=options[scanIndex];paintScan();
      if(options.length>1)requestScan(false);
    },first?450:pace);
  }
'''+s[end:]
 # Never allow a touch/opposite-button candidate to bypass automatic scanning.
 rep('if(action==="candidate"&&FH.switchAccess.enabled(game,settings.participants)&&game.phase==="harvest")','if(action==="candidate"&&!scanModeActive()&&FH.switchAccess.enabled(game,settings.participants)&&game.phase==="harvest")')
 rep('function canAct(){return ready&&game&&!ending&&!graphicsLost.size&&!document.querySelector("dialog[open]")&&$("gameNotice").hidden;}','function canAct(){return ready&&game&&!ending&&!document.hidden&&!graphicsLost.size&&!document.querySelector("dialog[open]")&&$("gameNotice").hidden;}')
 rep('    gate.open(550);const ticket=generation;', '    gate.open(550);requestScan();focusSwitchSurface();const ticket=generation;')
 rep('  function canAct(){','  function focusSwitchSurface(){if(game&&FH.switchAccess.enabled(game,settings.participants)&&!document.querySelector("dialog[open]")){const root=$("gameView");root.tabIndex=-1;root.focus({preventScroll:true});}}\n  function canAct(){')
 rep('placeFullscreenExit();allow();}));','placeFullscreenExit();allow();focusSwitchSurface();}));')
 s=s.replace('v1.8.2','v1.8.3')
 if demo:
  for token in ['indexedDB','localStorage','sessionStorage','saveSettings','settingsFile','loadSettings','photoInput','type="file"','.download=','FH.data.save','FH.data.load','FH.data.parse','FH.data.serialize']:assert token not in s,token
 return s
