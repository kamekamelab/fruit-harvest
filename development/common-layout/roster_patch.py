from pathlib import Path
import sys
src=Path(sys.argv[1])
s=src.read_text().replace("[1500,2500,4000]","[1500,2200,3000,4500]").replace("2500","2200")
# Only scan defaults should be changed; do not rewrite bundled assets or other timings.
s=src.read_text().replace("[1500,2500,4000]","[1500,2200,3000,4500]").replace('p.scanMs:2500','p.scanMs:2200').replace('person.scanMs||2500','person.scanMs||2200').replace('player.scanMs:2500','player.scanMs:2200')
def r(a,b):
 global s
 if s.count(a)!=1:raise ValueError((a[:90],s.count(a)))
 s=s.replace(a,b,1)
r('<script', '<script') if False else None
# Load this before the app uses it, without an external script request.
anchor=s.index('<script')
adapter=Path(__file__).with_name('adapter.js').read_text()
s=s[:anchor]+'<script>'+adapter+'</script>\n'+s[anchor:]
r('設定をファイルに保存</button><button id="loadSettings" class="button quiet">設定を読みこむ','写真付き・くだもの収穫専用JSONを書き出す</button><button id="loadSettings" class="button quiet">くだもの収穫専用JSONを読みこむ')
r('accept=".json,application/json" hidden></div><p class="privacy-note">','''accept=".json,application/json" hidden></div><section class="common-roster settings-group" aria-labelledby="commonRosterTitle"><h3 id="commonRosterTitle">共通の参加者JSON（写真なし）</h3><p class="small-note">呼び名・動物・操作方法だけを別のアプリに渡します。写真やゲームの途中経過は入りません。</p><button type="button" id="commonExport" class="button quiet">呼び名を確認して書き出す</button><button type="button" id="commonImport" class="button quiet">共通JSONを読みこむ</button><input type="file" id="commonFile" accept=".json,application/json" hidden><section id="commonReview" hidden><div id="commonDetail"></div><button type="button" id="commonApply" class="button primary"></button><button type="button" id="commonCancel" class="button quiet">やめる</button></section><p id="commonStatus" role="status" class="small-note"></p></section><p class="privacy-note">''')
r('    $("saveSettings").addEventListener("click",()=>{','''
    {
      const A=globalThis.ClassroomRosterAdapter, animals={rabbit:"🐰",cat:"🐱",bear:"🐻",bird:"🐦"};
      const animalIds=Object.fromEntries(Object.entries(animals).map(([k,v])=>[v,k]));
      const review=$("commonReview"),detail=$("commonDetail"),status=$("commonStatus");
      let request=0,pending=null,inputs=[],choose=null;
      function cancel(){request++;pending=null;choose=null;inputs=[];detail.replaceChildren();review.hidden=true;}
      $("commonCancel").onclick=cancel;
      $("optionsDialog").addEventListener("close",cancel);
      function message(text){status.textContent=text;}
      function text(txt){detail.append(el("p","small-note",txt));}
      function show(action){$("commonApply").textContent=action;review.hidden=false;}
      $("commonExport").onclick=()=>{
        if(game||fhIsSample)return;cancel();message("");
        pending={kind:"export",people:settings.participants.map(p=>({...p})),side:settings.switchButton==="right"?"right":"left"};
        text("初期値は番号です。必要なときだけ短い呼び名に変えてください。本名は入れないでください。");
        if(pending.people.some(p=>!animalIds[p.animal]))text("共通形式にない動物（いぬなど）やイラストなしは、うさぎに置き換えます。");
        pending.people.forEach((p,i)=>{
          const label=el("label","text-size-setting","参加者 "+(i+1)+" の呼び名"),input=el("input");
          input.type="text";input.maxLength=24;input.autocomplete="off";input.value=(i+1)+"ばん";label.append(input);detail.append(label);inputs.push(input);
        });
        show("共通JSONを書き出す");
      };
      $("commonImport").onclick=()=>{if(!game&&!fhIsSample)$("commonFile").click()};
      $("commonFile").onchange=async()=>{
        const file=$("commonFile").files[0];$("commonFile").value="";if(!file||game||fhIsSample)return;
        cancel();message("");const token=request,epoch=privacyEpoch;
        try{
          if(file.size>65536)throw Error("64KB以下の共通JSONを選んでください。");
          const list=A.parse(await file.text());if(token!==request||epoch!==privacyEpoch||game)return;
          pending={kind:"import",list,epoch};const base=A.fruitIn(list);
          text(list.length+"人を読み込みます。今の参加者（写真を含む）と途中経過を置き換えます。アプリの設定と自動保存のオン・オフは変えません。");
          text("動物と操作方法を引き継ぎます。別のアプリの段階・個数などは引き継ぎません。");
          if(base.needsButtonChoice){
            text("左と右のスイッチが混ざっています。このゲームでは全員同じ側を使います。ここで選ぶまでは読み込みません。");
            choose=el("select");choose.setAttribute("aria-label","全員で使うスイッチの側");
            for(const [v,l] of [["","左右を選ぶ"],["left","左クリック"],["right","右クリック"]]){const option=el("option",null,l);option.value=v;choose.append(option);}detail.append(choose);
          } else if(base.switchButton) text("スイッチは全員 "+(base.switchButton==="right"?"右クリック":"左クリック")+" になります。");
          show("確認して参加者を入れ替える");
        }catch(err){message(err.message);}
      };
      $("commonApply").onclick=()=>{
        if(!pending||game||fhIsSample)return;
        try{
          if(pending.kind==="export"){
            const safe=pending.people.map((p,i)=>({nickname:inputs[i].value,avatar:animalIds[p.animal]||"rabbit",input:p.inputMode==="switch"?"switch":"touch",button:pending.side,assist:p.scanMode==="scan"?"scan":"teacher",interval:p.scanMs||2200}));
            const url=URL.createObjectURL(new Blob([A.encode(safe)],{type:"application/json"})),a=el("a");
            a.href=url;a.download="共通_参加者設定_写真なし.json";document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),5000);
            cancel();message("写真の入っていない共通JSONを書き出しました。");return;
          }
          if(pending.epoch!==privacyEpoch){cancel();message("保存設定が変わりました。ファイルを選び直してください。");return;}
          const projected=A.fruitIn(pending.list,{chooseButton:choose?.value});
          if(projected.needsButtonChoice){message("左クリックか右クリックを選んでください。");return;}
          const participants=projected.participants.map((p,i)=>({...p,animal:animals[pending.list[i].avatar],scanMode:pending.list[i].assist,scanMs:pending.list[i].interval}));
          settings=FH.data.validate({...settings,participants,switchButton:projected.switchButton||settings.switchButton});
          resumeRecord=null;$("resumeBanner").hidden=true;participantsUI();preferences();remember(true);cancel();message("共通JSONの参加者を読み込みました。写真はありません。");
        }catch(err){message(err.message);}
      };
    }
    $("saveSettings").addEventListener("click",()=>{''')
# The original sample-state local is a snapshot pointer.
s=s.replace('fhIsSample','Boolean(fhSampleState)')
Path(sys.argv[2]).write_text(s)

