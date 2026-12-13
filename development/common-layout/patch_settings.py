from pathlib import Path
import re,sys
def patch(s):
 def rep(a,b):
  nonlocal s
  if s.count(a)!=1: raise ValueError(a[:160])
  s=s.replace(a,b,1)
 start=s.index('<dialog id="optionsDialog"')
 end=s.index('</dialog>',start)+len('</dialog>')
 old=s[start:end]
 d=old.replace('<h2>ゲームの設定</h2>','<h2>設定</h2>').replace('<p>音・動き・文字の大きさを変更できます。閉じると元の画面に戻ります。</p>','<p class="small-note">変更はその場で反映されます。</p>')
 pos='<label class="text-size-setting" for="playEnvironment">'
 d=d.replace(pos,'<section class="settings-group" aria-labelledby="individualHeading"><h3 id="individualHeading">個別設定</h3><p class="small-note" id="individualPlaying" hidden>名前・写真・操作方法や参加者データを変更するには、今のゲームを終えて準備画面に戻ります。</p><button id="openIndividuals" type="button" class="button wide" aria-expanded="false" aria-controls="individualHost">参加者の名前・写真・操作方法</button><button id="openRosterPrivacy" type="button" class="button quiet wide">端末への保存・データの消去</button><div id="individualHost" hidden></div><p id="individualStatus" class="small-note" role="status"></p></section><section class="settings-group" aria-labelledby="howHeading"><h3 id="howHeading">あそび方</h3>'+pos)
 d=d.replace('<label class="switch-label"><input id="playSoundSetting"','</section><section class="settings-group" aria-labelledby="displayHeading"><h3 id="displayHeading">表示と音</h3><label class="switch-label"><input id="playSoundSetting"')
 d=d.replace('<hr><button id="teacherButton"','</section><section class="settings-group" aria-labelledby="switchHeading"><h3 id="switchHeading">スイッチ</h3><label class="text-size-setting" for="optionsSwitchButton">使うボタン<select id="optionsSwitchButton"><option value="left">左クリック（標準）</option><option value="right">右クリック</option></select></label><button id="teacherButton"')
 d=d.replace('先生用の操作設定</button>','反応テスト・今の人の操作方法</button></section>')
 rep(old,d)
 rep('</style>',"""\n.settings-group{margin-block:15px;padding:14px;border:1px solid var(--line);border-radius:16px}
.settings-group h3{margin:0 0 8px;font-size:1.125rem}.settings-group .button{margin-top:8px}
#individualHost .people-panel{padding:0;box-shadow:none;border:0;margin-top:12px}
#individualHost .participants{grid-template-columns:minmax(0,1fr)}
#individualHost .setup-preferences,#individualHost .volume-row,#individualHost .section-heading h2{display:none}
</style>""")
 rep('    $("switchButtonSetting").value=settings.switchButton||"left";','    $("optionsSwitchButton").value=$("switchButtonSetting").value=settings.switchButton||"left";')
 rep('    $("teacherButton").hidden=!game;','    $("teacherButton").hidden=!game;\n    $("openIndividuals").hidden=$("openRosterPrivacy").hidden=Boolean(game);$("individualPlaying").hidden=!game;')
 rep('  function setupMessage(message,error=false){$("setupMessage").textContent=message;','  function setupMessage(message,error=false){if($("optionsDialog").open&& !$("individualHost").hidden)$("individualStatus").textContent=message;$("setupMessage").textContent=message;')
 old='    $("helpButton").addEventListener("click",()=>openDialog("helpDialog"));$("aboutButton").addEventListener("click",()=>openDialog("aboutDialog"));$("optionsButton").addEventListener("click",()=>{preferences();openDialog("optionsDialog");});'
 new="""    const people=document.querySelector(".people-panel"),position=document.createComment("people-panel-home");
    people.before(position);
    const host=$("individualHost");
    function showIndividual(privacy=false){
      if(game||!$("optionsDialog").open)return;
      host.hidden=false;host.append(people);$("openIndividuals").setAttribute("aria-expanded","true");\n      const privacyControls=$("keepRoster")?.closest(".privacy-note");\n      if(privacyControls&&!privacyControls.dataset.settingsPosition){privacyControls.dataset.settingsPosition="top";people.prepend(privacyControls); }
      if(privacy){const control=$("keepRoster")||$("saveSettings");if(control.getClientRects().length){control.focus();control.scrollIntoView({block:"nearest"});}}
    }
    const showSettings=()=>{preferences();openDialog("optionsDialog");};
    FH.openSettings=showSettings;
    FH.openIndividualSettings=()=>{showSettings();showIndividual();};
    $("openIndividuals").addEventListener("click",()=>showIndividual());
    $("openRosterPrivacy").addEventListener("click",()=>showIndividual(true));
    $("optionsDialog").addEventListener("close",()=>{if(host.contains(people))position.after(people);host.hidden=true;$("openIndividuals").setAttribute("aria-expanded","false");$("individualStatus").textContent="";});
    $("optionsSwitchButton").addEventListener("change",()=>{settings.switchButton=$("optionsSwitchButton").value;preferences();remember(true);});
    $("helpButton").addEventListener("click",()=>openDialog("helpDialog"));$("aboutButton").addEventListener("click",()=>openDialog("aboutDialog"));$("optionsButton").addEventListener("click",showSettings);"""
 rep(old,new)
 rep('photo:p.photo||null,inputMode:', 'photo:p.photo||null,animal:["🐰","🐻","🐱","🐶","🐦"].includes(p.animal)?p.animal:null,inputMode:')
 rep('    else container.textContent=/^','    else if(person.animal)container.textContent=person.animal;\n    else container.textContent=/^')
 anchor='      field.append(label,input);'
 rep(anchor,anchor+"""
      const animalLabel=el("label",null,"写真がないときのイラスト"),animal=el("select");
      animal.id="person-animal-"+index;animalLabel.htmlFor=animal.id;
      for(const [value,text] of [["","名前の文字"],["🐰","🐰 うさぎ"],["🐻","🐻 くま"],["🐱","🐱 ねこ"],["🐶","🐶 いぬ"],["🐦","🐦 ことり"]]){const option=el("option",null,text);option.value=value;animal.append(option);}
      animal.value=person.animal||"";animal.addEventListener("change",()=>{person.animal=animal.value||null;avatar(photo,person,index);rememberRemoval();});field.append(animalLabel,animal);
""")
 return s
if __name__=="__main__":
 src,dst=map(Path,sys.argv[1:]);dst.write_bytes(patch(src.read_bytes().decode()).encode())

