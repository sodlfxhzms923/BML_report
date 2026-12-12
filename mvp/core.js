"use strict";
const Compass = (() => {
  const weight = {상:120, 중:60, 하:0};
  const korea = t => new Date(t + 9*3600000).toISOString().slice(0,16);
  function deadline(value) {
    const time = Date.parse(value + ":00+09:00");
    if (!Number.isFinite(time) || korea(time) !== value) throw Error("마감 일시를 확인하세요.");
    return time;
  }
  function rank(tasks, now) {
    return tasks.filter(t=>t.due>now).map(t=>{
      const slack = Math.floor((t.due-now)/60000)-t.minutes;
      return {...t, slack, score:slack-weight[t.level]};
    }).sort((a,b)=>a.score-b.score || a.due-b.due || a.id-b.id);
  }
  function fresh(code, now) {
    return {code, tasks:[], next:1, round:1, since:null, original:null,
      order:[], choice:null, events:[{event:"open", time:now, round:1}]};
  }
  function record(s,event,time,id,position) {
    s.events.push({event,time,round:s.round,id,position,count:s.tasks.filter(t=>t.due>time).length,
      elapsed:s.since===null ? null : time-s.since, original:s.original});
  }
  function begin(s,now) {
    if (s.since===null && !s.choice) {
      s.since=now;
      record(s,"begin",now);
    }
  }
  function save(s,task,now) {
    if(s.choice) throw Error("먼저 착수를 확인하거나 다음 비교를 시작하세요.");
    const index=s.tasks.findIndex(t=>t.id===task.id);
    if(index<0 && s.tasks.length>=20) throw Error("과제는 최대 20개까지 등록할 수 있어요.");
    if(!task.name.trim() || task.name.length>60) throw Error("과제 이름을 1~60자로 적어 주세요.");
    if(!Number.isFinite(task.due) || task.due<=now) throw Error("미래의 마감 일시를 선택하세요.");
    if(!Number.isInteger(task.minutes)||task.minutes<1||task.minutes>10080)
      throw Error("예상 시간은 1~10,080분 사이 정수로 입력하세요.");
    if(!Object.hasOwn(weight,task.level)) throw Error("중요도를 선택하세요.");
    begin(s,now);
    const item={...task,name:task.name.trim(),id:index<0?s.next++:task.id};
    if(index<0) s.tasks.push(item);
    else s.tasks[index]=item;
    s.order=[];
    record(s,index<0?"add":"edit",now,item.id);
  }
  function remove(s,id,now) {
    if(s.choice || !s.tasks.some(t=>t.id===id)) throw Error("현재 삭제할 수 없습니다.");
    begin(s,now);
    s.tasks=s.tasks.filter(t=>t.id!==id);
    if(s.original===id) s.original=null;
    s.order=[];
    record(s,"delete",now,id);
  }
  function recommend(s,original,now) {
    const list=rank(s.tasks,now);
    if(s.choice || list.length<2) throw Error("마감 전 과제가 2개 이상 필요합니다.");
    if(!list.some(t=>t.id===original)) throw Error("원래 먼저 할 과제를 선택하세요.");
    begin(s,now);
    if(!list.some(t=>t.id===s.original)) s.original=original;
    s.order=list.map(t=>t.id);
    record(s,"rank",now,list[0].id,1);
  }
  function decide(s,id,now) {
    const current=rank(s.tasks,now).map(t=>t.id);
    if(s.choice || current.length<2 || !current.includes(id) || current.join()!==s.order.join())
      throw Error("과제 상태가 바뀌었습니다. 추천을 다시 확인하세요.");
    if(now<s.since) throw Error("기기 시간 설정을 확인하세요.");
    s.choice={id,position:s.order.indexOf(id)+1,time:now};
    record(s,"decision",now,id,s.choice.position);
  }
  function next(s,now) {
    if(!s.choice && s.since!==null) record(s,"abort",now);
    s.since=null; s.choice=null; s.order=[]; s.original=null; s.round++;
  }
  function start(s,now) {
    if(!s.choice) throw Error("최종 선택을 먼저 확정하세요.");
    const {id,position}=s.choice;
    if(!s.tasks.some(t=>t.id===id && t.due>now)) throw Error("마감이 지났습니다. 다음 비교를 시작하세요.");
    record(s,"start",now,id,position);
    s.tasks=s.tasks.filter(t=>t.id!==id);
    next(s,now);
  }
  function csv(s) {
    const rows=[["참여코드","실험","버전","회차","이벤트","시각_UTC","유효과제수","과제번호","순위","원래선택","경과_ms"]];
    for(const e of s.events) rows.push([s.code,"E1","rank_v1",e.round,e.event,
      new Date(e.time).toISOString(),e.count,e.id,e.position,e.original,e.elapsed]);
    return "\uFEFF"+rows.map(row=>row.join(",")).join("\r\n")+"\r\n";
  }
  return {fresh,korea,deadline,weight,rank,begin,save,remove,recommend,decide,start,next,csv};
})();
if(typeof module!=="undefined") module.exports=Compass;
