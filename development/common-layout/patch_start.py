from pathlib import Path
import sys
s=Path(sys.argv[1]).read_text()
def sub(a,b):
 global s
 assert s.count(a)==1,(a[:100],s.count(a))
 s=s.replace(a,b,1)
sub('<main id="setupView" class="setup-view">','''<main id="setupView" class="setup-view">
<section class="fh-common-home" aria-labelledby="fhHomeTitle">
 <div class="fh-home-top"><a href="../" style="color:#304b67">比較に戻る</a><button id="fhHomeSettings" type="button" class="button quiet" aria-haspopup="dialog">設定</button></div>
 <div class="fh-home-hero"><div id="fhHomeArt"></div><div class="fh-home-copy"><h1 id="fhHomeTitle">くだもの収穫</h1><p>みんなで あつめよう</p><p id="fhHomeSummary" class="small-note" aria-live="polite"></p>''')
sub('</span></button></div>\n<div class="setup-heading">','''</span></button><button type="button" id="fhSample" class="button quiet" disabled>サンプル</button></div></div></div></section>
<div class="setup-heading">''')
sub('</head><body>','''<style>
#setupView>.setup-heading,#setupView>.setup-layout,#setupView>#setupEnvironmentChoices{display:none}
.fh-common-home{max-width:52rem;margin-inline:auto;padding:0 clamp(8px,2vw,24px) 16px;color:#263953}
.fh-home-top{display:flex;justify-content:space-between;align-items:center;margin:0 0 8px}.fh-home-top .button{min-height:44px}
.fh-home-hero{display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:clamp(12px,3vw,28px);border:2px solid #a7b6ca;border-radius:24px;background:#eef6fc;padding:clamp(10px,3vw,28px)}
.fh-home-copy{text-align:center;min-width:0}.fh-home-copy h1{font-size:clamp(1.45rem,5vw,2.6rem);margin:0;color:#263953}.fh-home-copy p{margin:.35em 0}
.fh-common-home .setup-footer{position:static;display:flex;flex-direction:column;justify-content:center;align-items:stretch;padding:6px 0 0;gap:8px;background:none;border:none;box-shadow:none;margin:0}
.fh-home-copy #startButton{width:100%;margin:0;min-height:58px;font-size:1.15rem;background:#f2d16b;color:#242621}.fh-home-copy #fhSample{min-height:44px;align-self:center}.fh-home-copy #setupMessage:not(.error):empty{display:none}
#fhHomeArt .welcome-art{min-height:0;height:clamp(96px,25vh,260px);margin:0;border-radius:16px}
@media(max-width:575px){.fh-home-hero{grid-template-columns:1fr}.fh-home-top{margin-bottom:5px}#fhHomeArt .welcome-art{height:clamp(85px,18vh,140px)}}
@media(max-height:460px) and (orientation:landscape){#fhHomeArt .welcome-art{height:120px}.fh-home-copy h1{font-size:1.45rem}.fh-home-copy #startButton{min-height:46px}.fh-home-hero{padding:8px}.fh-common-home{padding-bottom:4px}}
</style></head><body>''')
sub('  function preferences(){','''  let fhSampleState=null;
  FH.isSampleGame=()=>fhSampleState!==null;
  function fhRosterReady(){
    return !!settings.participants.length&&settings.participants.every(p=>typeof p.name==="string"&&p.name.trim()&&(p.photo||p.animal));
  }
  function fhRefreshHome(){
    const startButton=$("startButton"),sample=$("fhSample");
    startButton.textContent=fhRosterReady()?"はじめる":"参加者を じゅんび";
    startButton.disabled=sample.disabled=!ready||photoLoads>0;
    $("fhHomeSummary").textContent=(settings.environment==="field"?"畑・うさぎ":"森・カラス")+" ／ "+settings.participants.length+"人";
  }
  function fhRestoreSample(){
    if(!fhSampleState)return false;
    ({settings,resumeRecord,lastFieldOrder}=fhSampleState);fhSampleState=null;applyEnvironment();return true;
  }
  function fhOpenHomeSettings(individual=false){
    const hook=individual?FH.openIndividualSettings:FH.openSettings;
    if(typeof hook==="function"){hook();return;}
    $("optionsButton").click();
  }
  function fhStartSample(){
    if(!ready||photoLoads||game||fhSampleState||document.querySelector("dialog[open]"))return;
    if(saveTimer)void remember(true);
    fhSampleState={settings,resumeRecord,lastFieldOrder};
    settings={...settings,participants:[1,2,3].map(n=>({name:n+"ばん",photo:null,inputMode:"direct",harvestMode:"touch"}))};
    try{start();}finally{if(!game){fhRestoreSample();fhRefreshHome();}}
  }
  function preferences(){
    fhRefreshHome();''')
sub('  function remember(immediate=false,storedSettings=null) {\n    clearTimeout(saveTimer);','  function remember(immediate=false,storedSettings=null) {\n    if(fhSampleState)return Promise.resolve();\n    clearTimeout(saveTimer);saveTimer=null;')
sub('    saveTimer=setTimeout(save,220);return lastSave;','    saveTimer=setTimeout(()=>{saveTimer=null;save();},220);return lastSave;')
sub('  function returnToSetup() {','  function returnToSetup() {\n    const wasSample=Boolean(fhSampleState);')
sub('    $("resumeBanner").hidden=true;\n    $("confetti").className="confetti";$("confetti").replaceChildren();participantsUI();preferences();setupMessage("名前・写真・むずかしさを確認して、はじめましょう。");remember(true);','    fhRestoreSample();$("resumeBanner").hidden=!resumeRecord;\n    $("confetti").className="confetti";$("confetti").replaceChildren();participantsUI();preferences();setupMessage("");if(!wasSample)remember(true);')
sub('    $("startButton").addEventListener("click",()=>{if(!$("setupView").hidden)start();});','''    $("fhHomeArt").append(document.querySelector(".welcome-art"));
    $("fhHomeSettings").addEventListener("click",()=>fhOpenHomeSettings());
    $("fhSample").addEventListener("click",fhStartSample);
    $("optionsDialog").addEventListener("close",fhRefreshHome);
    $("startButton").addEventListener("click",()=>{if($("setupView").hidden||!ready||photoLoads)return;if(fhRosterReady())start();else fhOpenHomeSettings(true);});
    document.addEventListener("input",e=>{if(e.target.matches?.("#participants input"))queueMicrotask(fhRefreshHome);});''')
sub('  function participantsUI() {\n    $("participants")','  function participantsUI() {\n    fhRefreshHome();\n    $("participants")')
sub('photoLoads--;$("startButton").disabled=!ready||photoLoads>0;','photoLoads--;fhRefreshHome();')
sub('ready=true;$("startButton").disabled=false;','ready=true;fhRefreshHome();')
s=s.replace('setupMessage("名前・写真・むずかしさを確認して、はじめましょう。");','setupMessage("");')
Path(sys.argv[2]).write_text(s)
