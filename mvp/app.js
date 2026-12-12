"use strict";
const $ = id=>document.getElementById(id);
const C=Compass, key="task-compass-v1";
const create=()=>C.fresh("TC"+Array.from(crypto.getRandomValues(new Uint8Array(6)),b=>b.toString(16).padStart(2,"0")).join(""),Date.now());
let s, editing=null;
try { s=JSON.parse(localStorage.getItem(key)); } catch {}
if(!s) s=create();
function persist(){
  try {localStorage.setItem(key,JSON.stringify(s));}
  catch { $("status").textContent="기기 저장이 차단됐어요. 닫기 전에 CSV를 저장하세요."; }
}
function showError(e){
  $("alert").textContent=e.message;
  $("alert").hidden=false;
  $("alert").scrollIntoView({block:"nearest"});
}
function act(fn){
  $("alert").hidden=true;
  $("status").textContent="";
  try {fn();} catch(e){showError(e);}
}
function clock(){
  const secs=s.since===null?0:Math.max(0,Math.floor(((s.choice?.time??Date.now())-s.since)/1000));
  $("clock").textContent=[Math.floor(secs/60),secs%60].map(n=>String(n).padStart(2,"0")).join(":");
  $("clockLabel").textContent=s.choice?"결정 완료":s.since===null?"결정 시간":"측정 중";
  $("begin").textContent=s.choice?"다음 비교":s.since===null?"측정 시작":"측정 중단";
}
function begin(){
  if(s.since===null&&!s.choice){C.begin(s,Date.now()); persist(); clock();}
}
$("entry").addEventListener("input",begin);
$("begin").onclick=()=>{
  if(s.since===null) return begin();
  if(!confirm(s.choice?"착수 확인 없이 다음 비교로 넘어갈까요?":"현재 측정을 중단할까요? 중단 기록과 등록한 과제는 남습니다.")) return;
  C.next(s,Date.now()); clearForm(); render();
};
function clearForm(){
  editing=null;
  $("entry").reset();
  $("formTitle").textContent="과제 추가";
  $("save").textContent="＋ 과제 추가";
  $("cancel").hidden=true;
}
function edit(t){
  editing=t.id;
  $("name").value=t.name;
  $("due").value=C.korea(t.due);
  $("minutes").value=t.minutes;
  $("entry").elements.level.value=t.level;
  $("formTitle").textContent="과제 수정";
  $("save").textContent="변경 저장";
  $("cancel").hidden=false;
  $("name").focus();
  $("entry").scrollIntoView({block:"center"});
}
$("cancel").onclick=clearForm;
$("entry").onsubmit=e=>{
  e.preventDefault();
  act(()=>{
    const now=Date.now(), original=s.original;
    C.save(s,{id:editing,name:$("name").value,due:C.deadline($("due").value),
      minutes:Number($("minutes").value),level:$("entry").elements.level.value},now);
    const active=C.rank(s.tasks,now);
    if(original!==null && active.some(t=>t.id===original) && active.length>=2)
      C.recommend(s,original,now);
    clearForm(); render();
    $("status").textContent="저장했어요. 마감 전 과제 2개부터 비교할 수 있어요.";
    if(innerWidth<=760) $("title").scrollIntoView({block:"start"});
  });
};
function node(parent,tag,text,cls=""){
  const el=document.createElement(tag);
  el.textContent=text; el.className=cls; parent.append(el); return el;
}
function button(parent,text,fn,cls=""){
  const b=node(parent,"button",text,cls);
  b.onclick=()=>act(fn);return b;
}
function render(){
  const now=Date.now(), active=C.rank(s.tasks,now);
  const ranked=s.order.length>0;
  $("code").textContent=s.code;
  $("empty").hidden=!!s.tasks.length;
  $("count").textContent=s.tasks.length;
  $("title").textContent=s.choice?"최종 선택":ranked?"추천 순서":"내 과제";
  $("entry").inert=!!s.choice;
  $("save").disabled=!!s.choice;
  $("save").textContent=s.choice?"선택 확정됨":editing?"변경 저장":"＋ 과제 추가";
  const list=$("list"), actions=$("actions");
  list.replaceChildren(); actions.replaceChildren();
  const items=ranked?[...active,...s.tasks.filter(t=>t.due<=now)]:s.tasks;
  let total=0;
  for(const t of items){
    const expired=t.due<=now, pos=s.order.indexOf(t.id)+1;
    const selected=s.choice?.id===t.id;
    const card=node(list,"article","",selected || (!s.choice&&pos===1)?"top":"");
    const row=node(card,"div","","row");
    node(row,"span",expired?"마감":selected?"선택":pos?pos+"순위":"#"+t.id,"tag");
    node(row,"strong",t.name);
    if(!s.choice){
      button(row,"수정",()=>edit(t));
      button(row,"삭제",()=>{
        if(!confirm("이 과제를 삭제할까요?")) return;
        C.remove(s,t.id,Date.now());
        if(editing===t.id) clearForm();
        render();
      });
    }
    node(card,"p",C.korea(t.due).replace("T"," ")+" 마감 · "+t.minutes+"분 · 중요도 "+t.level);
    if(pos && !expired){
      total+=t.minutes;
      node(card,"p","여유 "+t.slack+"분 − 중요도 보정 "+C.weight[t.level]+"분 = "+t.score+"점");
      if(t.slack<0) node(card,"p","지금 시작해도 시간이 부족해요.","warn");
      else if(now+total*60000>t.due) node(card,"p","이 순서로 진행하면 마감을 넘길 수 있어요.","warn");
      if(!s.choice) button(card,"이 과제로 결정",()=>{
        if(editing!==null) throw Error("수정을 저장하거나 취소하세요.");
        C.decide(s,t.id,Date.now()); clearForm(); render();
        actions.scrollIntoView({block:"nearest"});
      },"primary");
    }
  }
  if(s.choice){
    const chosen=s.tasks.find(t=>t.id===s.choice.id);
    node(actions,"p","결정 시간 측정이 끝났어요. 실제로 ‘"+chosen.name+"’ 과제를 시작한 뒤 아래 버튼을 눌러 주세요.");
    button(actions,"시작했어요",()=>{
      C.start(s,Date.now());render();
      $("status").textContent="착수를 기록하고 목록에서 제외했어요.";
    },"primary wide");
    button(actions,"착수 없이 다음 비교",()=>$("begin").click(),"wide");
  } else if(active.length>=2 && !ranked){
    const label=node(actions,"label","추천 전, 원래 먼저 하려던 과제는?");
    const sel=node(label,"select","");sel.id="original";
    sel.onfocus=begin;
    sel.add(new Option("과제를 선택하세요",""));
    for(const t of s.tasks.filter(x=>x.due>now)) sel.add(new Option("#"+t.id+" "+t.name,t.id));
    if(s.original!==null && active.some(t=>t.id===s.original)){
      sel.value=String(s.original); sel.disabled=true;
    }
    button(actions,"추천 순서 확인",()=>{
      if(editing!==null) throw Error("수정을 저장하거나 취소하세요.");
      if(s.since===null) throw Error("측정 시작을 누른 뒤 과제를 비교하세요.");
      C.recommend(s,Number(sel.value),Date.now());render();
      $("title").scrollIntoView({block:"nearest"});
    },"primary wide");
  } else if(ranked){
    node(actions,"p","점수가 낮을수록 우선해요. 동점이면 마감이 빠른 순, 입력 순으로 정해요. 실제로 먼저 할 과제를 선택하세요.");
  } else if(s.tasks.length) node(actions,"p","마감 전 과제를 "+(2-active.length)+"개 더 추가해 주세요.");
  clock();persist();
}
$("download").onclick=()=>{
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([C.csv(s)],{type:"text/csv;charset=utf-8"}));
  a.download=s.code+"-E1.csv";a.click();
  setTimeout(()=>URL.revokeObjectURL(a.href),3000);
};
$("reset").onclick=()=>{
  if(!confirm("과제와 측정 기록을 모두 지우고 새 참여 코드를 만들까요? 필요한 CSV를 먼저 저장하세요."))return;
  s=create(); clearForm(); $("alert").hidden=true; $("status").textContent=""; render();
};
let previousActive=C.rank(s.tasks,Date.now()).length;
if(!s.choice && s.order.length!==previousActive) s.order=[];
setInterval(()=>{
  clock();
  const current=C.rank(s.tasks,Date.now()).length;
  if(!s.choice && (s.order.length ? current!==s.order.length : current<previousActive)){
    s.order=[];render();
  }
  previousActive=current;
},500);
render();
