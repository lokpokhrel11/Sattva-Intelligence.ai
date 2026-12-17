document.addEventListener('DOMContentLoaded',()=>{const button=document.querySelector('.menu-button');const nav=document.querySelector('.site-nav');if(button&&nav){button.addEventListener('click',()=>{const open=nav.classList.toggle('open');button.setAttribute('aria-expanded',String(open));button.textContent=open?'Close':'Menu'});nav.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});const closeMenu=()=>{nav.classList.remove('open');button.setAttribute('aria-expanded','false');button.textContent='Menu'};document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){closeMenu();button.focus()}});document.addEventListener('click',e=>{if(nav.classList.contains('open')&&!nav.contains(e.target)&&!button.contains(e.target))closeMenu()})}document.querySelectorAll('table[data-sortable]').forEach(table=>{const body=table.tBodies[0];table.querySelectorAll('th button[data-column]').forEach(btn=>{btn.addEventListener('click',()=>{const index=Number(btn.dataset.column);const current=btn.getAttribute('aria-sort');const direction=current==='ascending'?'descending':'ascending';table.querySelectorAll('th button').forEach(other=>other.removeAttribute('aria-sort'));btn.setAttribute('aria-sort',direction);const rows=[...body.rows];rows.sort((a,b)=>{const av=(a.cells[index]?.dataset.sort||a.cells[index]?.textContent||'').trim();const bv=(b.cells[index]?.dataset.sort||b.cells[index]?.textContent||'').trim();const an=Number(av),bn=Number(bv);let result=!Number.isNaN(an)&&!Number.isNaN(bn)?an-bn:av.localeCompare(bv,undefined,{numeric:true,sensitivity:'base'});return direction==='ascending'?result:-result});rows.forEach(row=>body.appendChild(row))})})})});
/* Archive search: highlight every match and navigate between occurrences. */
document.addEventListener("DOMContentLoaded",()=>{
 const params=new URLSearchParams(location.search);
 const query=(params.get("archive_find")||"").trim();
 if(query.length<2)return;
 const main=document.querySelector("main");if(!main)return;
 // Folding for search: case, diacritics, and common Sanskrit romanizations 
// (sh = ś/ṣ, ri = ṛ) so "ashraya" finds "āśraya" and "krishna" finds "kṛṣṇa". 
function foldWithOffsets(text){ 
 const chars=Array.from(String(text||""));let out=[],off=[]; 
 chars.forEach((c,j)=>{for(const ch of c.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase()){out.push(/\s/.test(ch)?" ":ch);off.push(j);}}); 
 let f=[],o=[]; 
 for(let i=0;i<out.length;i++){ 
  if(out[i]===" "&&f[f.length-1]===" ")continue; 
  if((out[i]==="s"&&out[i+1]==="h")||(out[i]==="r"&&out[i+1]==="i")){f.push(out[i]);o.push(off[i]);i++;continue;} 
  f.push(out[i]);o.push(off[i]); 
 } 
 return {folded:f.join(""),offsets:o}; 
} 
 const normalize=s=>foldWithOffsets(s).folded;
 const needle=normalize(query).trim();
 if(!needle)return;
 const requested=Math.max(0,parseInt(params.get("archive_occurrence")||"0",10)||0);
 const walker=document.createTreeWalker(main,NodeFilter.SHOW_TEXT,{
  acceptNode(node){
   if(!node.nodeValue.trim()||node.parentElement?.closest("script,style,nav,button,select,textarea,mark,[contenteditable]"))return NodeFilter.FILTER_REJECT;
   return NodeFilter.FILTER_ACCEPT;
  }
 });
 const nodes=[];while(walker.nextNode())nodes.push(walker.currentNode);
 const marks=[];
 for(const node of nodes){
  const chars=Array.from(node.nodeValue);
  const {folded,offsets}=foldWithOffsets(node.nodeValue);
  const ranges=[];let from=0;
  while(from<folded.length){
   const i=folded.indexOf(needle,from);if(i<0)break;
   ranges.push([offsets[i],offsets[i+needle.length-1]+1]);
   from=i+Math.max(1,needle.length);
  }
  if(!ranges.length)continue;
  const fragment=document.createDocumentFragment();let last=0;
  for(const [start,end] of ranges){
   fragment.append(document.createTextNode(chars.slice(last,start).join("")));
   const mark=document.createElement("mark");
   mark.className="archive-find-mark";
   mark.textContent=chars.slice(start,end).join("");
   mark.style.cssText="background:#ffe27a;color:#171717;padding:1px 2px;border-radius:2px";
   fragment.append(mark);marks.push(mark);last=end;
  }
  fragment.append(document.createTextNode(chars.slice(last).join("")));
  node.replaceWith(fragment);
 }
 if(!marks.length)return;
 const bar=document.createElement("div");
 bar.setAttribute("role","region");bar.setAttribute("aria-label","Search match navigation");
 bar.style.cssText="position:fixed;z-index:9999;top:8px;left:50%;transform:translateX(-50%);width:max-content;max-width:calc(100vw - 24px);box-sizing:border-box;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;gap:8px;padding:9px 12px;border:1px solid #aa842c;border-radius:8px;background:#1e1e1e;color:#fff;box-shadow:0 3px 18px #0008;font:14px system-ui,sans-serif";
 const label=document.createElement("span");label.setAttribute("aria-live","polite");
 label.style.cssText="font-weight:600;margin-right:5px";
 const makeButton=(name,handler)=>{
  const button=document.createElement("button");button.type="button";button.textContent=name;
  button.style.cssText="border:1px solid #bfa05b;border-radius:5px;background:#f0d48d;color:#171717;font:inherit;font-weight:600;padding:5px 9px;cursor:pointer";
  button.addEventListener("click",handler);return button;
 };
 let current=Math.min(requested,marks.length-1);
 const choose=i=>{
  marks[current]?.removeAttribute("data-current");
  if(marks[current])marks[current].style.cssText="background:#ffe27a;color:#171717;padding:1px 2px;border-radius:2px";
  current=(i+marks.length)%marks.length;
  const selected=marks[current];selected.setAttribute("data-current","true");
  selected.style.cssText="background:#ffad21;color:#111;outline:3px solid #c95000;padding:2px 3px;border-radius:2px;font-weight:700";
  label.textContent='"'+query+'" · '+(current+1)+" of "+marks.length;
  selected.scrollIntoView({block:"center",behavior:"auto"});
 };
 const clear=()=>{
  const clean=new URL(location.href);
  clean.searchParams.delete("archive_find");clean.searchParams.delete("archive_occurrence");
  location.assign(clean.href);
 };
 bar.append(label,makeButton("← Previous",()=>choose(current-1)),makeButton("Next →",()=>choose(current+1)),makeButton("Clear",clear));
 document.body.append(bar);
 requestAnimationFrame(()=>choose(current));
});
// Theme switch: dark is the default; a visitor's choice of light is remembered on this device.
document.addEventListener('DOMContentLoaded',()=>{const wrap=document.querySelector('.site-header .nav-wrap');if(!wrap||wrap.querySelector('.theme-toggle'))return;const root=document.documentElement;const b=document.createElement('button');b.type='button';b.className='theme-toggle';b.innerHTML='<svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/></svg><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>';const label=()=>{const light=root.dataset.theme==='light';b.setAttribute('aria-label',light?'Switch to dark theme':'Switch to light theme');b.title=b.getAttribute('aria-label');b.setAttribute('aria-pressed',String(light))};label();b.addEventListener('click',()=>{if(root.dataset.theme==='light'){delete root.dataset.theme;try{localStorage.removeItem('si-theme')}catch(e){}}else{root.dataset.theme='light';try{localStorage.setItem('si-theme','light')}catch(e){}}label()});wrap.appendChild(b)});

// Sub-menus: one open at a time; Escape closes and returns focus; a click outside closes.
document.addEventListener('DOMContentLoaded',()=>{const tops=[...document.querySelectorAll('.site-nav .nav-top')];if(!tops.length)return;const close=except=>tops.forEach(b=>{if(b!==except){b.setAttribute('aria-expanded','false');document.getElementById(b.getAttribute('aria-controls'))?.classList.remove('open')}});tops.forEach(b=>b.addEventListener('click',e=>{e.stopPropagation();const open=b.getAttribute('aria-expanded')==='true';close(b);b.setAttribute('aria-expanded',String(!open));document.getElementById(b.getAttribute('aria-controls'))?.classList.toggle('open',!open)}));document.addEventListener('click',e=>{if(!e.target.closest('.nav-group'))close()});document.addEventListener('keydown',e=>{if(e.key!=='Escape')return;const o=tops.find(b=>b.getAttribute('aria-expanded')==='true');if(o){close();o.focus()}})});

// "On this page": built from the section headings of pages marked data-toc.
document.addEventListener('DOMContentLoaded',()=>{const main=document.querySelector('main[data-toc]');if(!main||main.querySelector('.page-toc'))return;const hs=[...main.querySelectorAll('h2')].filter(h=>!h.closest('.page-head,.episode-nav,.card,nav')&&h.textContent.trim());if(hs.length<4)return;const slug=t=>t.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'');const used=new Set([...document.querySelectorAll('[id]')].map(e=>e.id));const d=document.createElement('details');d.className='page-toc';d.open=matchMedia('(min-width: 900px)').matches;const s=document.createElement('summary');s.textContent='On this page';const ol=document.createElement('ol');hs.forEach(h=>{if(!h.id){let id=slug(h.textContent)||'section',k=id,i=2;while(used.has(k))k=id+'-'+i++;h.id=k;used.add(k)}const li=document.createElement('li'),a=document.createElement('a');a.href='#'+h.id;a.textContent=h.textContent.trim();li.appendChild(a);ol.appendChild(li)});d.append(s,ol);const head=main.querySelector('.page-head');const wrap=document.createElement('div');wrap.className='container';wrap.style.marginTop='28px';wrap.appendChild(d);(head?head.after(wrap):main.prepend(wrap))});
