((root,factory)=>{const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;else root.ClassroomRosterAdapter=api})(globalThis,()=>{
"use strict";
const avatars={rabbit:"🐰",cat:"🐱",bear:"🐻",bird:"🐦"}, intervals=[1500,2200,3000,4500];
function clean(list){
 if(!Array.isArray(list)||list.length<1||list.length>12)throw Error("参加者は1〜12人です。");
 return list.map((p,i)=>{
  if(!p||typeof p.nickname!=="string"||p.nickname.length>24||/[\u0000-\u001f\u007f]/.test(p.nickname)||!Object.hasOwn(avatars,p.avatar)||!["touch","switch"].includes(p.input))throw Error("呼び名・動物・操作方法を確認してください。");
  return {nickname:p.nickname.trim()||((i+1)+"ばん"),avatar:p.avatar,input:p.input,button:p.button==="right"?"right":"left",assist:p.assist==="scan"?"scan":"teacher",interval:intervals.includes(p.interval)?p.interval:2200};
 });
}
function parse(text){
 if(typeof text!=="string"||new TextEncoder().encode(text).length>65536)throw Error("64KB以下のJSONを選んでください。");
 let raw;try{raw=JSON.parse(text)}catch{throw Error("JSONを読み取れませんでした。")}
 if(raw?.type!=="classroom-roster"||raw.version!==1)throw Error("共通の参加者設定ファイルを選んでください。");
 return clean(raw.participants);
}
function encode(list){return JSON.stringify({type:"classroom-roster",version:1,participants:clean(list)},null,2)}
const noScan=list=>list.some(p=>p.input==="switch"&&p.assist==="scan");
function fruitIn(list,{chooseButton}={}){
 const a=clean(list), sides=[...new Set(a.filter(p=>p.input==="switch").map(p=>p.button))];
 if(sides.length>1&&!sides.includes(chooseButton))return {needsButtonChoice:true,choices:sides};
 return {participants:a.map(p=>({name:p.nickname,photo:null,inputMode:p.input==="switch"?"switch":"direct",harvestMode:"touch"})),switchButton:chooseButton&&sides.includes(chooseButton)?chooseButton:sides[0],warnings:[...((sides.length>1)?["この教材ではスイッチの左右は全員共通です。"]:[]),"この教材では動物イラストを選べません。",...(noScan(a)?["この教材では走査を引き継げません。"]:[])]};
}
function crepeIn(list){
 const a=clean(list);
 return {participants:a.map((p,i)=>({id:i+1,name:p.nickname,animal:avatars[p.avatar],photo:"",stage:1,lineMax:5,totalMax:5,inputMode:p.input==="switch"?p.button:"direct"})),warnings:[...(noScan(a)?["この教材では走査を引き継げません。"]:[]),"段階・個数は引き継がず、初期設定から始めます。"]};
}
const buttonSide=v=>v==="right"?"right":"left";
function narrowed(names){return names.map((v,i)=>{const n=typeof v==="string"?v.trim():"";if(!n)return (i+1)+"ばん";if(n.length>24)throw Error("呼び名は24文字以内です。設定で短い呼び名に直してください。");return n})}
function fruitOut(list,switchButton){
 const names=narrowed(list.map(p=>p.name));
 return encode(list.map((p,i)=>({nickname:names[i],avatar:"rabbit",input:p.inputMode==="switch"?"switch":"touch",button:buttonSide(switchButton)})));
}
function crepeOut(list){
 const names=narrowed(list.map(p=>p.name));
 const lookup={"🐰":"rabbit","🐇":"rabbit","🐱":"cat","🐈":"cat","🐻":"bear","🐦":"bird","🐤":"bird"};
 return encode(list.map((p,i)=>({nickname:names[i],avatar:lookup[p.animal]||"rabbit",input:["left","right"].includes(p.inputMode)?"switch":"touch",button:buttonSide(p.inputMode)})));
}
return Object.freeze({clean,parse,encode,fruitIn,fruitOut,crepeIn,crepeOut});
});
