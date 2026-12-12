// 로컬 Edge 또는 Chromium에서 격리된 임시 페이지로 화면 흐름을 확인한다.
const fs=require('node:fs'), path=require('node:path'), os=require('node:os');
const {pathToFileURL}=require('node:url');
const {spawnSync}=require('node:child_process');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'task-compass-'));
const browser=process.env.BROWSER_EXE || 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const root=path.join(__dirname,'..');
function exercise(){
  const q=id=>document.getElementById(id);
  const check=(b,m)=>{if(!b)throw Error(m)};
  const click=(scope,t)=>{
    const btn=[...document.querySelectorAll(scope+' button')].find(x=>x.textContent===t);
    check(btn,t);btn.click();
  };
  try{
    window.confirm=()=>true;
    const width=innerWidth;
    function fit(){check(document.documentElement.scrollWidth<=width,'너비 초과');}
    fit();q('begin').click();
    for(const h of [6,3,8]){
      q('name').value='자동시험'+h;
      q('minutes').value='40';
      q('due').value=Compass.korea(Date.now()+h*3600000);
      q('save').click();
    }
    check(q('count').textContent==='3','추가');
    click('#list','수정'); q('name').value='자동수정'; q('save').click();
    check(q('list').textContent.includes('자동수정'),'수정');
    click('#list','삭제');check(q('count').textContent==='2','삭제');
    q('original').value='3'; click('#actions','추천 순서 확인');
    check(document.querySelector('.top strong').textContent==='자동시험3','정렬');fit();
    click('#list','이 과제로 결정');check(q('clockLabel').textContent==='결정 완료','확정');
    click('#actions','시작했어요');fit();
    check(q('count').textContent==='1','착수');
    let name;HTMLAnchorElement.prototype.click=function(){name=this.download};
    q('download').click();check(name.endsWith('-E1.csv'),'내보내기');
    check(JSON.parse(localStorage.getItem('task-compass-v1')).events.at(-1).event==='start','저장');
    q('reset').click();check(q('count').textContent==='0','초기화');
    document.body.textContent='TEST_OK_'+width;
  }catch(e){document.body.textContent='TEST_FAILED_'+e.message;}
}
try{
  for(const file of ['core.js','app.js','style.css','compass.svg']) fs.copyFileSync(path.join(root,file),path.join(dir,file));
  const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
  const file=path.join(dir,'test.html');
  const page=html.replace('</body>','<script>window.addEventListener("load",'+exercise.toString()+')</script></body>');
  for(const width of [1280,360]){
    fs.writeFileSync(file,'<!doctype html><meta charset="utf-8"><body><iframe width="'+width+'" height="900" onload="document.body.textContent=this.contentDocument.body.textContent" srcdoc="'+page.replaceAll('&','&amp;').replaceAll('"','&quot;')+'"></iframe></body>');
    const run=spawnSync(browser,['--headless','--disable-gpu','--no-first-run','--disable-background-networking',
      '--user-data-dir='+path.join(dir,'profile'+width),'--window-size=1460,1000','--dump-dom',pathToFileURL(file).href],
      {encoding:'utf8',windowsHide:true,timeout:25000});
    if(run.error) throw run.error;
    const result=run.stdout.match(/<body>TEST_(.*?)<\/body>/);
    if(!result || result[1]!=='OK_'+width) throw Error((result?.[1]||run.stdout.slice(-350))+' '+run.stderr.slice(-300));
    console.log(width+'px 화면 기능 검사 통과');
  }
}finally{
  fs.rmSync(dir,{recursive:true,force:true,maxRetries:5,retryDelay:250});
}
