// Shared helpers: safe text, tooltips, line chart
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const gbp=n=>'£'+Math.round(n).toLocaleString('en-GB'),r1=n=>(Math.round(n*10)/10).toFixed(1);
const MON=['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'],my=d=>MON[+d.slice(5,7)-1]+' '+d.slice(0,4);
{const t=document.createElement('div');t.id='tip';t.setAttribute('role','status');document.body.append(t);
const show=(e,x,y)=>{t.textContent=e.dataset.t;t.style.display='block';t.style.left=Math.max(8,Math.min(x+14,innerWidth-t.offsetWidth-8))+'px';t.style.top=(y+18+t.offsetHeight>innerHeight?y-t.offsetHeight-10:y+16)+'px'};
addEventListener('pointermove',e=>{const m=e.target.closest?.('[data-t]');m?show(m,e.clientX,e.clientY):t.style.display='none'});
addEventListener('focusin',e=>{if(e.target.dataset?.t){const b=e.target.getBoundingClientRect();show(e.target,b.left+20,b.bottom-10)}});addEventListener('focusout',()=>t.style.display='none')}
// series:[{name,color,v:[]}], x:[iso dates], o:{min,max,unit}
function lines(el,x,series,o){const W=Math.max(280,el.clientWidth),H=o.h||270,L=44,R=o.r??118,T=14,B=30,X=i=>L+i*(W-L-R)/(x.length-1),Y=v=>T+(o.max-v)/(o.max-o.min)*(H-T-B);
let s='';for(let k=0;k<=4;k++){const v=o.min+(o.max-o.min)*k/4;s+=`<line x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}" stroke="var(--line)"/><text x="${L-8}" y="${Y(v)+4}" text-anchor="end">${+v.toFixed(1)}${o.unit}</text>`}
const st=Math.ceil((x.length-1)/Math.max(2,Math.floor((W-L-R)/95)));for(let i=0;i<x.length;i+=st)s+=`<text x="${X(i)}" y="${H-6}" text-anchor="${i?'middle':'start'}">${my(x[i])}</text>`;
const ends=[];for(const q of series){let d='',pen=0;q.v.forEach((v,i)=>{if(v==null){pen=0;return}d+=(pen?'L':'M')+X(i).toFixed(1)+' '+Y(v).toFixed(1);pen=1});s+=`<path d="${d}" fill="none" stroke="${q.color}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
const i=q.v.findLastIndex(v=>v!=null);if(i>=0){s+=`<circle cx="${X(i)}" cy="${Y(q.v[i])}" r="4.5" fill="${q.color}" stroke="var(--bg)" stroke-width="2"/>`;ends.push({q,x:X(i),y:Y(q.v[i]),l:Y(q.v[i])})}}
ends.sort((a,b)=>a.y-b.y).forEach((e,i)=>{if(i&&e.l-ends[i-1].l<18)e.l=ends[i-1].l+18});
if(R>60)ends.forEach(e=>s+=`<path d="M${e.x+6} ${e.y}L${W-R+14} ${e.l}" stroke="var(--mute)" fill="none" stroke-width=".8"/><text x="${W-R+18}" y="${e.l+4}" style="fill:var(--ink)">${esc(e.q.short||e.q.name)}</text>`);
const w=(W-L-R)/(x.length-1);x.forEach((d,i)=>s+=`<rect x="${X(i)-w/2}" y="${T}" width="${w}" height="${H-T-B}" fill="transparent" data-t="${esc(my(d)+'\n'+series.map(q=>q.name+': '+(q.v[i]==null?'not published':q.v[i]+o.unit)).join('\n'))}"/>`);
el.setAttribute('viewBox',`0 0 ${W} ${H}`);el.style.height=H+'px';el.innerHTML=s}
const onSize=(el,f)=>{let w=0;new ResizeObserver(()=>{if(el.clientWidth!==w){w=el.clientWidth;f()}}).observe(el)};
