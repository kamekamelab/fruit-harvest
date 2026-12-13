from pathlib import Path
import sys
src=Path(sys.argv[1])
text=src.read_text()
def r(a,b):
 global text
 if text.count(a)!=1:raise RuntimeError((a[:90],text.count(a)))
 text=text.replace(a,b,1)
r('harvestMode:p.harvestMode||"touch"};', 'harvestMode:p.harvestMode||"touch",scanMode:p.scanMode==="scan"?"scan":"teacher",scanMs:[1500,2500,4000].includes(p.scanMs)?p.scanMs:2500};')
r('const takingLabel=el("label",null,"森での取り方"),taking=el("select");', '''
      const scanControls=el("div","scan-options"),methodLabel=el("label",null,"スイッチでの えらび方"),method=el("select");
      method.id="person-scan-"+index;methodLabel.htmlFor=method.id;
      const intervalLabel=el("label",null,"光る間隔"),interval=el("select");
      interval.id="person-scan-ms-"+index;intervalLabel.htmlFor=interval.id;
      for(const [value,label] of [["teacher","先生がえらぶ"],["scan","光ったものを本人がえらぶ"]]){const option=el("option",null,label);option.value=value;method.append(option);}
      for(const value of [1500,2500,4000]){const option=el("option",null,(value/1000)+"秒");option.value=String(value);interval.append(option);}
      method.value=person.scanMode==="scan"?"scan":"teacher";interval.value=String(person.scanMs||2500);
      function scanControlsState(){
        scanControls.hidden=mode.value!=="switch";interval.disabled=method.value!=="scan";
        if(mode.value==="switch"&&method.value==="scan")goal.textContent="ひかっている作物を、スイッチで えらびます。";
      }
      mode.addEventListener("change",scanControlsState);
      method.addEventListener("change",()=>{person.scanMode=method.value;goal.textContent=FH.switchAccess.purpose(mode.value);scanControlsState();rememberRemoval();});
      interval.addEventListener("change",()=>{person.scanMs=Number(interval.value);rememberRemoval();});
      scanControls.append(methodLabel,method,intervalLabel,interval);field.append(scanControls);scanControlsState();
      const takingLabel=el("label",null,"森での取り方"),taking=el("select");''')
r('direct:(action,id)=>FH.switchAccess.direct(game,settings.participants,action,id),','direct:(action,id)=>scanModeActive()&&action==="pick"?null:FH.switchAccess.direct(game,settings.participants,action,id),')
r('  function render() {\n    if(!game)return;', '''  let scanTimer=null,scanIndex=-1;
  function scanModeActive(){
    const person=game&&settings.participants[game.turnIndex];
    return person?.inputMode==="switch"&&person.scanMode==="scan";
  }
  function scanStop(clear=true){
    clearTimeout(scanTimer);scanTimer=null;scanIndex=-1;
    if(clear&&scanModeActive()){switchCandidate=null;for(const node of buttons.values())node.classList.remove("switch-candidate");}
  }
  function requestScan(first=true){
    if(!scanModeActive()||game.phase!=="harvest"||!canAct()||document.hidden||!$("turnHandoff").hidden){scanStop();return;}
    if(scanTimer!==null)return;
    const player=settings.participants[game.turnIndex],turn=game.turnNumber,ticket=generation;
    const pace=[1500,2500,4000].includes(player.scanMs)?player.scanMs:2500;
    scanTimer=setTimeout(()=>{
      scanTimer=null;
      if(!game||ticket!==generation||turn!==game.turnNumber||game.phase!=="harvest"||!canAct()||document.hidden||!scanModeActive()||!$("turnHandoff").hidden){scanStop();return;}
      const options=game.remaining.filter(id=>game.face==="basket"||M.typeOf(id)===game.face);
      if(!options.length){scanStop();return;}
      scanIndex=(scanIndex+1)%options.length;switchCandidate=options[scanIndex];render();requestScan(false);
    },first?450:pace);
  }
  function render() {
    if(!game)return;''')
r('if(switchTurn!==game.turnNumber){switchTurn=game.turnNumber;switchCandidate=null;}','if(switchTurn!==game.turnNumber){scanStop();switchTurn=game.turnNumber;switchCandidate=null;}\n    if(scanModeActive()&&phase!=="harvest")scanStop();')
r('else if(phase==="harvest")guide.textContent=switchCandidate?','else if(phase==="harvest"&&scanModeActive())guide.textContent=switchCandidate?"ひかっている 作物を とる\\nスイッチを 1回":"つぎに ひかる 作物を みよう";\n      else if(phase==="harvest")guide.textContent=switchCandidate?')
r('  function allow(){if(canAct())gate.open();else gate.block();}','  function allow(){if(canAct()){gate.open();requestScan();}else{gate.block();scanStop();}}')
r('    }else if(action==="pick"&&game.phase==="harvest"){\n      if(!game.remaining.includes(id))return;','    }else if(action==="pick"&&game.phase==="harvest"){\n      if(!game.remaining.includes(id))return;\n      scanStop();')
r('dispatch({type:"FINISH_PICK"});gate.open(0,0);','dispatch({type:"FINISH_PICK"});gate.open(0,0);requestScan();')
r('gate.block();$(id).showModal();if(game&&id==="teacherDialog")','gate.block();scanStop();$(id).showModal();if(game&&id==="teacherDialog")')
r('settings.participants[game.turnIndex].inputMode=$("teacherInputMode").value;','scanStop();settings.participants[game.turnIndex].inputMode=$("teacherInputMode").value;')
r('    $("fullscreenButton").addEventListener','    document.addEventListener("visibilitychange",()=>{if(document.hidden)scanStop();else if(canAct())requestScan()});\n    $("fullscreenButton").addEventListener')
Path(sys.argv[2]).write_text(text)

