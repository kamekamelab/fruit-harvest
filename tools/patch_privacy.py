import sys
from pathlib import Path

def patch(s):
 def sub(a,b):
  nonlocal s
  assert s.count(a)==1, a
  s=s.replace(a,b,1)
 sub('  function remember(immediate=false,storedSettings=null) {','''  let keepRoster=false, privacyEpoch=0, legacyAvailable=false, storeEpoch=0;
  const privateRoster=settings=>({...settings,participants:FH.data.defaults().participants});
  function writePrivacyControls(){
    if(!$("loadSettings").closest("[hidden]") && !$("keepRoster")){
      const controls=el("p","privacy-note"),label=el("label"),box=el("input"),clear=el("button","button quiet","端末の参加者データを消去");
      box.id="keepRoster";box.type="checkbox";label.append(box," このブラウザに参加者の名前・写真と途中経過を自動保存する");
      clear.id="clearRoster";clear.type="button";
      controls.append(label,document.createElement("br"),"共用端末ではオフを推奨します。消去前に旧版を開いている別タブを閉じてください。書き出したJSONには名前・写真が含まれ、端末のデータを消去しても別途残ります。",document.createElement("br"),clear);
      $("saveSettings").parentElement.after(controls);
      box.addEventListener("change",async()=>{
        keepRoster=box.checked;
        if(!keepRoster){resumeRecord=null;$("resumeBanner").hidden=true;}
        else {try{storeEpoch=Number(await FH.data.epoch())||0;}catch{}}
        if(!keepRoster){
          try{storeEpoch=await FH.data.revoke({...privateRoster(settings)},false);}
          catch{setupMessage("端末の保存内容を更新できませんでした。",true);return;}
        }
        if(!await remember(true)){setupMessage("端末の保存内容を更新できませんでした。ブラウザのサイトデータから消去してください。",true);return;}setupMessage(keepRoster?"このブラウザに自動保存します。":"自動保存をオフにし、今回の保存データを消去しました。旧版のデータも消去するには「端末の参加者データを消去」を押してください。");
      });
      clear.addEventListener("click",async()=>{
        if(!confirm("このブラウザの参加者の名前・写真・途中経過を消去しますか？ 書き出したJSONは消えません。"))return;
        ++privacyEpoch;keepRoster=false;box.checked=false;resumeRecord=null;$("resumeBanner").hidden=true;
        settings=privateRoster(settings);participantsUI();
        try{storeEpoch=await FH.data.revoke(privateRoster(settings),true);}
        catch{setupMessage("端末のデータを消去できませんでした。ブラウザのサイトデータから消去してください。",true);return;}
        $("restoreLegacy").hidden=true;legacyAvailable=false;
        setupMessage("このブラウザの参加者データを消去しました。書き出したJSONは必要に応じて別途削除してください。");
      });
      const previous=el("button","button quiet","以前の保存データを読み込む");
      previous.id="restoreLegacy";previous.type="button";previous.hidden=!legacyAvailable;
      controls.append(previous);
      previous.addEventListener("click",async()=>{
        if(!confirm("以前の保存データには名前・写真が含まれます。共用端末ではなく、先生が管理する端末で読み込んでください。読み込みますか？"))return;
        try{
          const epoch=++privacyEpoch;const old=await FH.data.loadLegacy();if(!old)return;
          const next=FH.data.validate(old.settings);await FH.data.checkPhotos(next);
          if(epoch!==privacyEpoch)return;
          settings=next;resumeRecord=null;$("resumeBanner").hidden=true;participantsUI();preferences();await remember(true);
          setupMessage("以前の参加者を読み込みました。以前の途中経過は読み込みません。");
        }catch{setupMessage("以前のデータを読み込めませんでした。",true);}
      });
    }
    if($("keepRoster"))$("keepRoster").checked=keepRoster;
  }
  function remember(immediate=false,storedSettings=null) {''')
 sub('''      let valid;try{valid=FH.data.validate(storedSettings||settings);}catch{return Promise.resolve();}
      const value={formatVersion:1,settings:valid,resume:game?{settings:valid,game:structuredClone(game)}:resumeRecord};''','''      let valid;try{valid=FH.data.validate(keepRoster?(storedSettings||settings):privateRoster(settings));}catch{return Promise.resolve();}
      const value={formatVersion:1,keepRoster,settings:valid,resume:keepRoster?(game?{settings:valid,game:structuredClone(game)}:resumeRecord):null};''')
 sub('''          settings=FH.data.validate(saved.settings);await FH.data.checkPhotos(settings);
          if(saved.resume){''','''          keepRoster=saved.keepRoster===true;
          settings=FH.data.validate(keepRoster?saved.settings:privateRoster(saved.settings));
          if(keepRoster)await FH.data.checkPhotos(settings);
          if(keepRoster&&saved.resume){''')
 sub('''      applyEnvironment();participantsUI();preferences();$("resumeBanner").hidden=!resumeRecord;ready=true;''','''      if(saved?.formatVersion===1&&!keepRoster)await remember(true);
      applyEnvironment();participantsUI();preferences();writePrivacyControls();$("resumeBanner").hidden=!resumeRecord;ready=true;''')
 sub('''      $("loadSettings").disabled=true;$("startButton").disabled=true;
      try{''','''      const loadEpoch=privacyEpoch;
      $("loadSettings").disabled=true;$("startButton").disabled=true;
      try{''')
 sub('''        const next=FH.data.parse(await file.text());await FH.data.checkPhotos(next);
        settings=next;''','''        const next=FH.data.parse(await file.text());await FH.data.checkPhotos(next);
        if(loadEpoch!==privacyEpoch)return;
        settings=next;''')
 sub('lastSave=lastSave.catch(()=>{}).then(()=>FH.data.save(value)).catch(()=>{','const epoch=storeEpoch;lastSave=lastSave.catch(()=>{}).then(()=>FH.data.save(value,epoch)).then(ok=>{if(!ok){keepRoster=false;if($("keepRoster"))$("keepRoster").checked=false;resumeRecord=null;$("resumeBanner").hidden=true;}return ok;}).catch(()=>{')
 sub('toast("端末への自動保存が使えません。設定はファイルに保存できます。");}', 'toast("端末への自動保存が使えません。設定はファイルに保存できます。");}return false;')
 sub('person.photo=image;participantsUI();remember();','person.photo=image;participantsUI();rememberRemoval();')
 sub('rememberName(person);avatar(photo,person,index);remember();','rememberName(person);avatar(photo,person,index);if(person.name.trim())rememberRemoval();')
 sub('async function local(mode,value)', 'async function local(mode,value,key="sessionPrivacyV1")')
 sub('const request=mode==="readonly"?store.get("session"):store.put(value,"session");','const request=mode==="readonly"?store.get(key):value===undefined?store.delete(key):store.put(value,key);')
 sub('load:()=>local("readonly"),save:value=>local("readwrite",value)', 'load:()=>local("readonly"),save:(value,epoch)=>writeGuarded(value,epoch),epoch:()=>local("readonly",undefined,"privacyEpoch"),revoke:(settings,all)=>writeGuarded({formatVersion:1,keepRoster:false,settings,resume:null},null,all),loadLegacy:()=>local("readonly",undefined,"session"),clearLegacy:()=>local("readwrite",undefined,"session")')
 sub('const local=FH.data.load().catch(()=>null);','const local=FH.data.epoch().then(epoch=>{storeEpoch=Number(epoch)||0;return FH.data.load();}).catch(()=>null);const legacy=FH.data.loadLegacy().then(x=>x?.formatVersion===1,()=>false);')
 sub('preferences();writePrivacyControls();','preferences();legacyAvailable=await Promise.race([legacy,new Promise(resolve=>setTimeout(()=>resolve(false),500))]);writePrivacyControls();')
 sub('  FH.data=Object.freeze({defaults,validate,parse,serialize,', """  async function writeGuarded(value,expected,all=false){
    const database=await db();
    return new Promise((resolve,reject)=>{
      const tx=database.transaction("local","readwrite"), store=tx.objectStore("local"), read=store.get("privacyEpoch");let result=false;
      read.onsuccess=()=>{
        const current=Number(read.result)||0;
        if(expected===null){result=current+1;store.put(result,"privacyEpoch");if(all)store.delete("session");}
        else if(expected===current)result=true;
        if(result)store.put(value,"sessionPrivacyV1");
      };
      tx.oncomplete=()=>resolve(result);tx.onerror=()=>reject(tx.error);tx.onabort=()=>reject(tx.error);
    });
  }
  FH.data=Object.freeze({defaults,validate,parse,serialize,""")
 return s
if __name__=='__main__':
 a,b=map(Path,sys.argv[1:])
 b.write_bytes(patch(a.read_bytes().decode()).encode())
