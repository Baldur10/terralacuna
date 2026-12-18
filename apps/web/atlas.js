'use strict'
const $=id=>document.getElementById(id), root=document.documentElement
const on=(id,fn)=>$(id).onclick=fn
const dialog=document.querySelector('dialog')
function openPanel(title,html){
  $('title').textContent=title
  $('body').innerHTML=html
  dialog.showModal()
}
if(typeof atlas==='undefined'||atlas.synthetic!==true) throw Error('Missing fixture')
const {width:w,height:h,classes}=atlas
const title={'0':'No mapped water','X':'Excluded','F':'Mapped flood','W':'Water only','?':'Missing input','!':'Contradiction','O':'Outside acquisition'}
const notes={
 X:'The exclusion mask blocks a reliable reading. A zero cannot establish dry ground or safety.',
 '0':'Both valid inputs report no mapped water. This does not establish safety.',
 F:'Mapped as flood in this simulation. Depth and damage remain unknown.',
 W:'Water is mapped without a flood signal. No historical reference layer is supplied.',
 '?':'The water observation is missing. A negative flood code alone is insufficient.',
 '!':'Flood and water disagree under this profile. Preserve both values.',
 O:'An independent simulated footprint places this cell outside the pass.'}
const next={X:'Seek an independent observation.',O:'Find a pass covering this cell.','!':'Review the source definitions.','?':'Recover the missing input.'}
const connections={check:'Compare flood zeros with the exclusion mask.',effort:'Survey visits describe effort. Missing visits cannot establish absence.',exposure:'Length measures overlap. Route closure remains unknown.'}
let x=9,y=13,z=1,pass,view
function draw(id,raw){
 const canvas=$(id),c=canvas.getContext('2d'),u=24
 canvas.width=w*u;canvas.height=h*u
 const cols=w/z,rows=h/z
 const left=Math.max(0,Math.min(w-cols,x-Math.floor(cols/2)))
 const top=Math.max(0,Math.min(h-rows,y-Math.floor(rows/2)))
 view={left,top,rows,cols}
 c.scale(z,z)
 const fill={F:'#1b5e8a',W:'#1b5e8a',X:'#c98a2e',O:'#faf9f6','0':'#e8e3d8','?':'#fffcf0','!':'#9b2924'}
 for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){
  const a=left+i,b=top+j,s=pass.cells[b*w+a],f=classes[s].raw[1]
  let k=raw?(f===1?'F':f===0?'0':'O'):s
  if(!raw&&((k==='X'&&!$('mask').checked)||(k==='W'&&!$('water').checked))) k='–'
  c.save();c.translate(i*u,j*u)
  c.fillStyle=fill[k]||'#bdbab2';c.fillRect(0,0,u,u)
  c.fillStyle='FW!'.includes(k)?'#fff':'#232721'
  c.globalAlpha=.65
  if(k==='X'){c.beginPath();c.moveTo(0,u);c.lineTo(u,0);c.lineWidth=2;c.stroke()}
  else if(k==='0'){c.globalAlpha=.27;c.fillRect(9,12,6,2)}
  else if(k==='O'){c.beginPath();c.arc(12,12,4,0,7);c.stroke()}
  else if('FW'.includes(k)){c.fillRect(3,12,18,2);if(k==='W')c.fillRect(3,6,18,2)}
  else {c.font='bold 20px monospace';c.fillText(k,6,19)}
  c.restore()
 }
 c.strokeStyle='#21282133';c.lineWidth=1
 for(let i=0;i<=cols;i+=4)c.strokeRect(i*u,0,4*u,rows*u)
 for(let j=0;j<=rows;j+=4)c.strokeRect(0,j*u,cols*u,4*u)
 canvas.parentNode.style.setProperty('--bar',500*z/w+'%')
 const px=(x-left)*u,py=(y-top)*u
 for(const [color,size] of [['white',8],['black',4]]){
  c.strokeStyle=color;c.lineWidth=size;c.strokeRect(px,py,u,u)
  c.beginPath();c.arc(px+12,py+12,30,0,Math.PI*2);c.stroke()
 }
}
function selected(){
 const k=pass.cells[y*w+x]
 return {synthetic:true,version:atlas.version,date:pass.date,row:y+1,column:x+1,code:k,...classes[k],
   inputs:'E F W footprint, 255 missing',source:atlas.origin,tag:'Data',interpretation:notes[k],nativeMetres:20,sha256:pass.summary.sha256}
}
function render(){
 pass=atlas.passes[+$('date').value]
 const r=selected(),s=pass.summary,k=r.code
 $('pin').textContent='R'+(y+1)+' · C'+(x+1)+'   /   '+title[k]+' ↓'
 $('row').value=y+1;$('col').value=x+1
 $('ratio').textContent=s.zeros?s.excluded_zero+' / '+s.zeros+' · '+(100*s.fraction).toFixed(1)+'%':'Unavailable'
 $('unknown').textContent=(s.states.unresolved||0)+' / '+w*h
 $('evidence').innerHTML='<small>Data · '+r.date+' UTC</small><h2>'+title[k]+'</h2><code>Exclusion '+r.raw[0]+' · Flood '+r.raw[1]+'<br>Water '+r.raw[2]+' · Cover '+r.raw[3]+'</code><p>255 means missing.</p><h3>Interpretation</h3><p>'+notes[k]+'</p><h3>Next observation</h3><p>'+(next[k]||'Compare with independent dated evidence.')+'</p>'
 $('warning').textContent=[$('mask').checked?'':'Exclusions',$('water').checked?'':'Water only'].filter(Boolean).join(' and ')
 if($('warning').textContent)$('warning').textContent+=' hidden in grey. Counts unchanged.'
 $('connection').textContent=connections[$('relation').value]
 $('level').textContent=z+'×';$('plus').disabled=z===2;$('minus').disabled=z===1
 draw('mapA',true);draw('mapB',false)
}
function select(a,b){x=Math.max(0,Math.min(w-1,a));y=Math.max(0,Math.min(h-1,b));render()}
for(const id of ['mapA','mapB']){
 on(id,e=>{const box=$(id).getBoundingClientRect()
 select(view.left+Math.floor((e.clientX-box.left)*view.cols/box.width),view.top+Math.floor((e.clientY-box.top)*view.rows/box.height))})
 $(id).onkeydown=e=>{
  const move={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key]
  if(move){e.preventDefault();select(x+move[0],y+move[1])}
 }
}
function tab(raw){
 document.querySelector('.maps').classList.toggle('raw',raw)
 $('tabA').setAttribute('aria-pressed',raw);$('tabB').setAttribute('aria-pressed',!raw)
}
on('tabA',()=>tab(true));on('tabB',()=>tab(false))
for(const id of ['date','mask','water','relation'])$(id).onchange=render
document.querySelector('#inspect form').onsubmit=e=>{e.preventDefault();select(+$('col').value-1,+$('row').value-1)}
on('reset',()=>{z=1;$('date').value='0';$('relation').value='check';$('mask').checked=$('water').checked=true;tab(false);select(9,13)})
on('plus',()=>{z=2;render()});on('minus',()=>{z=1;render()})
on('gaps',()=>{for(let i=1;i<=w*h;i++){let p=(y*w+x+i)%(w*h)
 if('!?OX'.includes(pass.cells[p])&&pass.cells[p]!==pass.cells[y*w+x]){select(p%w,Math.floor(p/w));break}}})
function theme(dark){root.dataset.mode=dark?'dark':'light';$('mode').textContent=dark?'Light':'Dark'}
theme(matchMedia('(prefers-color-scheme:dark)').matches)
on('mode',()=>theme(root.dataset.mode!=='dark'))
on('solid',()=>{$('solid').setAttribute('aria-pressed',root.toggleAttribute('data-solid'))})
on('method',()=>openPanel('How to read the pair','<p>A shows flood codes alone. B checks exclusion, flood, water and independent simulated coverage together. Neither is a reproduction of the provider viewer.</p><p>Both dates use fictional local cells. The denominator includes valid flood zeros across the entire grid. The numerator counts those also excluded. This is not a flood error rate.</p><p>Data and Interpretation are shown separately. No Situated knowledge or Speculation has been collected.</p><p>Generated locally · MIT · v1.0.0 · No measured Beki pixels. Native row digest</p><code>'+pass.summary.sha256+'</code>'))
function table(headers,rows){return '<table><thead><tr>'+headers.map(v=>'<th scope="col">'+v+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table>'}
on('detail',()=>{
 const rule=$('relation').value
 const list=atlas.edges.filter(e=>e.ruleRef===rule)
 openPanel('Separate synthetic transect','<p>Five 20 m cells · 29 Jun 2024 UTC · aligned by cell ID. Independent of the map and pass picker.</p><p>'+connections[rule]+'</p>'+table(['Cell','Evidence','Status'],list.map(e=>[+e.anchor+1,e.metrics?.m!=null?e.metrics.m+' m '+e.metrics.category.replaceAll('_',' '):e.metrics?.visits?e.metrics.visits+' visits':e.metrics?'Masked '+e.metrics.masked:'Unknown',e.status==='matched'?'Matched':e.reason]))+'<p>No mortality, disruption or safety conclusion follows.</p>')
})
on('records',()=>openPanel('Native grid · '+pass.date,table(['State','Cells'],Object.entries(pass.summary.states).map(([s,n])=>[s.replaceAll('_',' '),n]))+'<p>Use Find to inspect any row and column. Export CSV for all cells.</p>'))
function save(name,type,data){
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([data],{type}));a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
on('export',()=>{
 openPanel('Export synthetic evidence','<p>Selected record or full native grid · '+pass.date+' · MIT</p><button id="json">Cell JSON</button> <button id="csv">Grid CSV</button> <button id="print">Print pair</button>')
 on('json',()=>save('synthetic-cell.json','application/json',JSON.stringify(selected(),null,2)))
 on('csv',()=>save('synthetic-grid.csv','text/csv','synthetic,date,row,col,E,F,W,coverage,state,reason,metres,version,license\n'+[...pass.cells].map((k,i)=>[true,pass.date,1+Math.floor(i/w),1+i%w,...classes[k].raw,classes[k].state||'unresolved',classes[k].reason,20,atlas.version,'MIT'].join(',')).join('\n')))
 on('print',()=>{dialog.close();window.print()})
})
tab(false);render();$('failure').hidden=true;$('workspace').hidden=false

on('tools',()=>{
 const showing=document.querySelector('aside').classList.toggle('expanded')
 $('tools').setAttribute('aria-expanded',showing)
 $('tools').textContent=showing?'Close tools':'Layers & links'
})

let saved
window.onbeforeprint=()=>{
 saved=[z,$('water').checked,$('mask').checked]
 z=1;$('water').checked=$('mask').checked=true;render()
}
window.onafterprint=()=>{
 if(saved){[z,$('water').checked,$('mask').checked]=saved;render();saved=null}
}
