from pathlib import Path
import re, sys

def patch(s):
 def rep(a,b):
  nonlocal s
  if s.count(a)!=1: raise ValueError(f'Expected one occurrence: {a[:80]}')
  s=s.replace(a,b,1)
 footer=re.search(r'<div class="setup-footer">[^\n]+?</button></div>',s).group()
 rep(footer,'')
 rep('<main id="setupView" class="setup-view">','<main id="setupView" class="setup-view">\n'+footer)
 CSS="""/* Compact game controls without reducing the enlarged-text mode. */
@media(max-width:1024px){
 .setup-footer{position:sticky;top:0;z-index:6;background:var(--bg);padding:8px;margin:0 0 12px}
 .setup-footer:has(input:focus){position:static}
 body.playing{overflow:auto;touch-action:pan-y}
 body.playing .game-view{touch-action:pan-y}
 body.playing .game-view :is(.turn-panel,.player-card,.orchard-column,.orchard-stage,.orchard-stage canvas,.board-caption){touch-action:pan-y}
 :root:not([data-ui-size="32"]) body.playing .game-view{display:grid;grid-template-columns:minmax(0,1fr);height:auto;min-height:calc(100dvh - var(--header-height));gap:8px;overflow:visible;padding:8px;align-items:start}
 :root:not([data-ui-size="32"]) .game-view .turn-panel{grid-row:1;display:grid;align-items:center;grid-template-columns:minmax(0,1fr) minmax(120px,1fr);gap:6px;padding:7px;overflow:visible}
 :root:not([data-ui-size="32"]) .game-view .player-card{padding:6px;min-height:64px;gap:6px}
 :root:not([data-ui-size="32"]) .game-view .active-avatar{width:42px;height:42px}
 :root:not([data-ui-size="32"]) .game-view .active-person h2{height:auto;font-size:1.1rem}
 :root:not([data-ui-size="32"]) .game-view .dice-stage{height:110px;min-height:110px;margin:0}
 :root:not([data-ui-size="32"]) .game-view .turn-order{grid-column:1/-1;margin:0;min-height:0;gap:4px}
 :root:not([data-ui-size="32"]) .game-view .order-person{width:32px;height:32px;padding:0}
 :root:not([data-ui-size="32"]) .game-view .order-person .avatar{width:24px;height:24px}
 :root:not([data-ui-size="32"]) .game-view .orchard-stage{height:clamp(265px,45dvh,460px);min-height:0;flex:none}
 .game-view .dice-stage-label{min-width:0;width:max-content;max-width:100%;padding-inline:5px}
 .game-view .turn-handoff{position:fixed}
}
@media(max-width:1024px) and (orientation:landscape) and (min-width:550px){
 :root:not([data-ui-size="32"]) body.playing .game-view{grid-template-columns:minmax(0,1fr) minmax(184px,29vw)}
 :root:not([data-ui-size="32"]) .game-view .turn-panel{grid-column:2;grid-template-columns:minmax(0,1fr)}
 :root:not([data-ui-size="32"]) .game-view .turn-panel > *{grid-column:1;grid-row:auto}\n :root:not([data-ui-size="32"]) .game-view .orchard-column{grid-column:1;grid-row:1}
 :root:not([data-ui-size="32"]) .game-view .orchard-stage{height:clamp(150px,calc(100dvh - var(--header-height) - 105px),450px)}
}
"""
 rep('</style>','\n'+CSS+'\n</style>')
 rep('const secondary=event.pointerType==="mouse"&&event.button===2;','const secondary=event.pointerType==="mouse"&&event.button===2;\n      const switchButton=options.switchButton?.() ?? -1;\n      const switchPress=event.pointerType==="mouse"&&event.button===switchButton;')
 rep('if(secondary){\n        event.preventDefault();','if(switchPress){\n        event.preventDefault();')
 rep('event.buttons===undefined||event.buttons===2','event.buttons===undefined||event.buttons===(switchButton===2?2:1)')
 rep('const button=actionFor(event.target);\n      if(!button&&','const button=actionFor(event.target);\n      // The opposite mouse button selects a fruit for the learner, never harvests it.\n      if(secondary && !(switchButton===0 && button?.dataset.gameAction==="pick"))return;\n      if(!button && matchMedia("(max-width:1024px)").matches)return;\n      if(!button&&')
 rep('dataset.uiSize!=="32"&&!event.target.closest?.("[data-scroll]")','dataset.uiSize!=="32"&&!matchMedia("(max-width:1024px)").matches&&!event.target.closest?.("[data-scroll]")')
 rep('    secondary:()=>FH.switchAccess.secondary','    switchButton:()=>FH.switchAccess.enabled(game,settings.participants)?(settings.switchButton==="right"?2:0):-1,\n    secondary:()=>FH.switchAccess.secondary')
 rep('environment:raw.environment||"forest"', 'switchButton:raw.switchButton==="right"?"right":"left",environment:raw.environment||"forest"')
 select='<label class="text-size-setting" for="switchButtonSetting">スイッチのボタン（全員共通）<select id="switchButtonSetting"><option value="left">左クリック（標準）</option><option value="right">右クリック</option></select></label><p class="small-note">先生が作物を選ぶにはタッチ、キーボード、またはスイッチと反対のマウスボタンを使います。</p>'
 rep('<h3>スイッチの反応テスト</h3>',select+'<h3>スイッチの反応テスト</h3>')
 rep('右クリック信号を1回ずつ使います。','先生の操作で選んだスイッチのボタンを1回ずつ使います。')
 rep('先生が作物を左クリック・タッチで候補にし','先生が作物をタッチ、またはスイッチと反対のボタンで候補にし')
 rep('右クリックの反応テスト','選んだボタンの反応テスト')
 rep('ゲーム画面内の位置にかかわらず右クリックで操作できます。どの作物の出目でも、先生と相談して左クリック・タッチで候補にします。','ゲーム画面内で、上で選んだボタンのスイッチを使えます。先に先生がタッチ、キーボード、または反対のボタンで作物を選びます。')
 rep('    $("textSizeSetting").value=String(settings.fontSize);','    $("switchButtonSetting").value=settings.switchButton||"left";\n    $("textSizeSetting").value=String(settings.fontSize);')
 rep('    let testCount=0,testHeld=false,testPointer=null;','    let testCount=0,testHeld=false,testPointer=null;\n    $("switchButtonSetting").addEventListener("change",()=>{settings.switchButton=$("switchButtonSetting").value;testCount=0;testHeld=false;testPointer=null;$("switchTestResult").textContent="まだ押されていません";remember(true);});')
 rep('      if(!$("teacherDialog").open||event.pointerType!=="mouse"||event.button!==2)return;','      const right=settings.switchButton==="right";\n      if(!$("teacherDialog").open||event.pointerType!=="mouse"||event.button!==(right?2:0))return;')
 rep('if(testHeld||event.buttons!==2)','if(testHeld||event.buttons!==(right?2:1))')
 rep('testCount+"回（右クリック）"','testCount+"回（"+(right?"右":"左")+"クリック）"')
 return s

if __name__=='__main__':
 src,dst=map(Path,sys.argv[1:])
 dst.write_bytes(patch(src.read_bytes().decode()).encode())

