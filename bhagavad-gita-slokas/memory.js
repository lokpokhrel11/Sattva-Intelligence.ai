(() => {
'use strict';
const $=id=>document.getElementById(id), data=window.GITA_DATA.shlokas.slice().sort((a,b)=>a.chapter-b.chapter||a.verse-b.verse), key='gita-memory-v2';
let records={};
try {
  const saved=JSON.parse(localStorage.getItem(key)||'{}');
  if(saved&&typeof saved==='object'&&!Array.isArray(saved)) records=saved;
} catch(e){}
const nep=x=>String(x).replace(/\d/g,d=>'०१२३४५६७८९'[d]);
const ref=v=>`${v.chapter}.${v.verse}`, day=86400000, intervals=[1,3,7,14,30,60,120];
let queue=[], index=0, revealed=false, hints=0;
const save=()=>{try{localStorage.setItem(key,JSON.stringify(records));$('mem-status').textContent='प्रगति सुरक्षित छ।';}catch(e){$('mem-status').textContent='प्रगति सुरक्षित गर्न सकिएन। Backup गर्नुहोस्।';}};
const due=v=>records[ref(v)]&&records[ref(v)].due<=Date.now();
const words=v=>v.sanskrit.trim().split(/\s+/u);
const normalize=s=>s.normalize('NFC').replace(/[।॥|\s]/gu,'').replace(/\u200c|\u200d/gu,'');
function stats(){const n=data.filter(v=>records[ref(v)]).length, m=data.filter(v=>(records[ref(v)]?.level||0)>=4).length;$('mem-stats').textContent=nep(`अभ्यास गरेका ${n}/${data.length}, पक्का भएका ${m}, आज दोहोर्‍याउने ${data.filter(due).length}`);}
function start(){const ch=$('mem-chapter').value, scope=data.filter(v=>ch==='all'||String(v.chapter)===ch), mode=$('mem-session').value;queue=mode==='due'?scope.filter(due):mode==='new'?scope.filter(v=>!records[ref(v)]).slice(0,Number($('mem-limit').value)):scope;index=0;render();}
function render(){revealed=false;hints=0;$('mem-answer').value='';$('mem-feedback').textContent='';$('mem-ratings').hidden=true;stats();const v=queue[index];$('mem-exercise').hidden=!v;if(!v){$('mem-empty').textContent='यस समूहमा अभ्यास बाँकी छैन। अर्को समूह छान्नुहोस्।';return;}$('mem-empty').textContent='';$('mem-ref').textContent=nep(`गीता ${ref(v)} (${index+1}/${queue.length})`);prompt();}
function prompt(){
  const verse=queue[index];
  if(!verse)return;
  const mode=$('mem-mode').value, target=$('mem-prompt'), w=words(verse);
  if(revealed||mode==='read') window.GitaPada.render(target, verse);
  else if(mode==='first') target.textContent=w.slice(0,2+hints).join(' ')+' …';
  else if(mode==='line') {
    const padas=window.GitaPada.lines(verse);
    target.textContent=padas.slice(0,Math.min(3,1+hints)).map(pada=>pada.text+pada.pause).join('\n')+' …';
  } else if(mode==='blank') target.textContent=w.map((word,i)=>i%3===1&&i>=hints?'____':word).join(' ');
  else target.textContent=hints?w.slice(0,hints).join(' ')+' …':'श्लोक स्मरण गर्नुहोस्।';
  if(revealed) window.GitaPada.renderWords($('mem-words'), verse); else $('mem-words').replaceChildren();
  $('mem-meaning').textContent=revealed?verse.meaning:'';
}
function reveal(){if(!queue[index])return;revealed=true;prompt();$('mem-ratings').hidden=false;}
function rate(level){const v=queue[index];if(!v||!revealed)return;const k=ref(v), old=records[k]||{level:0,attempts:0};let next=level===0?0:level===1?Math.max(0,old.level-1):Math.min(7,old.level+1);if(hints||$('mem-mode').value==='read')next=Math.min(next,1);records[k]={level:next,attempts:old.attempts+1,due:Date.now()+(level===0?600000:intervals[Math.max(0,next-1)]*day)};save();index++;render();}
for(const c of [...new Set(data.map(v=>v.chapter))]){const o=document.createElement('option');o.value=c;o.textContent=nep(`अध्याय ${c}`);$('mem-chapter').append(o);}
$('mem-start').onclick=start;$('mem-mode').onchange=render;$('mem-hint').onclick=()=>{hints++;prompt();};$('mem-reveal').onclick=reveal;$('mem-check').onclick=()=>{const v=queue[index];if(!v)return;const a=$('mem-answer').value;if(!a.trim())return;const answer=normalize(a);const exact=answer===normalize(v.sanskrit)||answer===normalize(v.cadence);$('mem-feedback').textContent=exact?'पाठ मिल्यो।':'पाठ फरक छ। मूल पाठसँग तुलना गर्नुहोस्।';reveal();};document.querySelectorAll('[data-memory-rating]').forEach(b=>b.onclick=()=>rate(Number(b.dataset.memoryRating)));$('mem-skip').onclick=()=>{index++;render();};
$('mem-export').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify({version:2,records},null,2)],{type:'application/json'}));a.download='gita-progress.json';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);};$('mem-import').onchange=async e=>{try{const x=JSON.parse(await e.target.files[0].text());if(x.version!==2||!x.records||typeof x.records!=='object')throw Error();const clean={};for(const v of data){const r=x.records[ref(v)];if(r&&Number.isInteger(r.level)&&r.level>=0&&r.level<=7&&Number.isFinite(r.due)&&Number.isInteger(r.attempts)&&r.attempts>=0)clean[ref(v)]=r;}records={...records,...clean};save();start();}catch(e){$('mem-status').textContent='Backup पढ्न सकिएन।';}};start();
})();
