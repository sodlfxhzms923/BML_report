const test=require('node:test');
const assert=require('node:assert/strict');
const C=require('../core');
const now=Date.UTC(2026,0,1);
const task=(hours,minutes,level='하')=>({name:'원문',due:now+hours*3600000,minutes,level});
function pair(){
  const s=C.fresh('TC123',now);
  C.begin(s,now);
  C.save(s,task(4,60),now+1000);
  C.save(s,task(6,180,'상'),now+2000);
  return s;
}
test('PRD 예시 점수와 순서',()=>{
  const list=C.rank(pair().tasks,now);
  assert.deepEqual(list.map(t=>[t.id,t.score]),[[2,60],[1,180]]);
});
test('동점이면 마감일, 입력 순으로 비교',()=>{
  const s=C.fresh('TC123',now);
  for(const t of [task(4,120),task(3,60),task(3,60)]) C.save(s,t,now);
  assert.deepEqual(C.rank(s.tasks,now).map(t=>t.id),[2,3,1]);
});
test('마감 경계 제외, 분 내림과 시간 부족',()=>{
  const list=C.rank([task(1,60),task(0,1)],now+1);
  assert.equal(list.length,1);assert.equal(list[0].slack,-1);
});
test('한국 시간 고정 및 유효하지 않은 날짜 거부',()=>{
  assert.equal(C.deadline('2026-01-01T09:00'),now);
  assert.throws(()=>C.deadline('2026-02-30T09:00'));
});
test('잘못된 입력과 최대 20건 제한',()=>{
  const s=pair();
  for(const patch of [{minutes:0},{minutes:10081},{minutes:1.5},{due:now},{name:' '},{level:'없음'}])
    assert.throws(()=>C.save(s,{...task(1,1),...patch},now));
  for(let i=2;i<20;i++) C.save(s,task(1,1),now);
  assert.throws(()=>C.save(s,task(2,15),now));
});
test('수정과 삭제 후 재계산, 한 건 집계 제외',()=>{
  const s=pair(); C.save(s,{...task(1,50),id:1},now);
  C.recommend(s,2,now);assert.deepEqual(s.order,[1,2]);
  C.remove(s,2,now);assert.equal(s.original,null);
  assert.throws(()=>C.recommend(s,1,now));
});
test('시간 측정은 입력과 수정부터 최종 결정까지, 착수는 별개',()=>{
  const s=pair();C.recommend(s,1,now+5000); C.decide(s,2,now+7900);
  assert.equal(s.events.at(-1).elapsed,7900);
  assert.equal(s.events.at(-1).position,1);
  assert.equal(s.events.at(-1).original,1);
  assert.throws(()=>C.decide(s,2,now+8000));
  C.start(s,now+10000);assert.throws(()=>C.start(s,now+11000));
  assert.equal(s.tasks.length,1);assert.equal(s.events.at(-1).event,'start');
});
test('하위 선택도 보존하고 만료 후 확정은 차단',()=>{
  const s=pair(); C.recommend(s,1,now);
  assert.throws(()=>C.decide(s,1,now+5*3600000));
  C.decide(s,1,now+3000);assert.equal(s.choice.position,2);
});
test('중단 기록과 CSV 개인정보 제외',()=>{
  const s=pair(); C.next(s,now+9000);
  const csv=C.csv(s);
  assert.ok(csv.startsWith('\uFEFF'));assert.match(csv,/abort/);
  assert.doesNotMatch(csv,/원문/);assert.doesNotMatch(csv,/decision|start/);
  assert.ok(csv.trim().split('\r\n').every(l=>l.split(',').length===11));
});
test('20건 정렬을 30회 반복해 결과 일관성 확인',()=>{
  const items=Array.from({length:20},(_,i)=>({...task(20-i,5),id:i+1}));
  for(let n=0;n<30;n++) assert.equal(C.rank(items,now)[0].id,20);
});
