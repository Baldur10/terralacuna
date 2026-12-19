'use strict'
const $=id=>document.getElementById(id), root=document.documentElement
const on=(id,fn)=>$(id).onclick=fn
const dialog=document.querySelector('dialog')
function openPanel(title,html){
  $('title').textContent=title
  $('body').innerHTML=html
  dialog.showModal()
}
if(typeof atlas==='undefined'||atlas.synthetic!==true||!atlas.beki||atlas.beki.synthetic!==false) throw Error('Missing fixture')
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
on('method',()=>openPanel('How to read the pair','<p>A shows flood codes alone. B checks exclusion, flood, water and independent simulated coverage together. Neither is a reproduction of the provider viewer.</p><p>Both dates use fictional local cells. The denominator includes valid flood zeros across the entire grid. The numerator counts those also excluded. This is not a flood error rate.</p><p>Data and Interpretation are shown separately. No Situated knowledge or Speculation has been collected.</p><p>This grid contains no measured Beki pixels. Archival counts from a separate reviewed run are under Beki counts. They are not drawn on these cells.</p><p>Generated locally · MIT · v1.0.0 · Native row digest</p><code>'+pass.summary.sha256+'</code>'))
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
const n=v=>Number(v).toLocaleString('en-GB')
const esc=s=>String(s).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))
function csvField(value){
 const text=String(value)
 return /[",\n]/.test(text)?'"'+text.replaceAll('"','""')+'"':text
}
function bekiCsv(){
 if(atlas.beki.status==='unavailable'){
  return [
   ['caveat','Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025'].map(csvField).join(','),
   ['caveat','No flood advice follows.'].map(csvField).join(','),
   ['status','unavailable',atlas.beki.reason,'scientific clearance not granted'].map(csvField).join(',')
  ].join('\n')
 }
 const head=['record','pass','date','orbit','window_cells','in_footprint','not_acquired','observed_water','water_with_flood_code','water_layer_only','observed_dry','unreadable','published_flooded','published_unflooded','excluded_among_unflooded','excluded_nodata','excluded_and_flooded','overlap_exclusion','overlap_flood','overlap_water','empty_slices','reference_vintage','reference_used_in_states','nominal_km2','kind']
 const lines=[
  ['caveat','Contains modified Copernicus Emergency Management Service information 2022, 2024 and 2025'].map(csvField).join(','),
  ['caveat','No flood advice follows.'].map(csvField).join(','),
  ['caveat','observed_dry is a demo label that can include missing flood or water codes and does not establish dry ground.'].map(csvField).join(','),
  head.join(',')
 ]
 for(const p of atlas.beki.passes){
  const empty=p.slices.filter(s=>s.emptyOverlap).length
  lines.push(['archival-pass',p.id,p.date,p.orbit,p.window,p.inFootprint,p.notAcquired,p.observedWater,p.waterWithFloodCode,p.waterLayerOnly,p.observedDry,p.unreadable,p.publishedFlooded,p.publishedUnflooded,p.excludedAmongUnflooded,p.excludedNodata,p.excludedAndFlooded,p.overlapExclusion,p.overlapFlood,'unrecorded',empty,p.referenceVintage,false,p.nominalKm2,atlas.beki.kind].join(','))
 }
 const j=atlas.beki.julyResidual
 lines.push(['note','july-residual',j.pass,'remainder',j.remainder,'explained',j.explained,'excluded_among_unflooded',j.excludedAmongUnflooded].join(','))
 return lines.join('\n')
}
function bindBekiExports(b){
 on('bekiJson',()=>save('beki-archival.json','application/json',JSON.stringify(b,null,2)))
 on('bekiCsv',()=>save('beki-archival.csv','text/csv',bekiCsv()))
}
function bekiPassHtml(p){
 const b=atlas.beki
 const tags=Object.entries(b.tags).map(([k,v])=>'<div><h3>'+esc(k)+'</h3><p>'+esc(v)+'</p></div>').join('')
 const caveats=b.caveats.map(c=>'<li>'+esc(c)+'</li>').join('')
 const slices=p.slices.map(s=>{
  const lead=s.emptyOverlap
   ? 'No valid exclusion cells in this clipped window. Empty overlap, not a dry reading. Excluded share unavailable.'
   : 'Valid '+n(s.valid)+' · excluded '+n(s.excluded)+' · flood code 1 '+n(s.flooded)+' · excluded and nodata '+n(s.excludedNodata)
  return '<li><code>'+esc(s.item)+'</code> '+esc(s.time)+' — '+lead+'</li>'
 }).join('')
 const july=p.id===b.julyResidual.pass?'<p><strong>Unexplained remainder '+n(b.julyResidual.remainder)+'.</strong> '+esc(b.julyResidual.note)+' Excluded among flood zeros remains '+n(b.julyResidual.excludedAmongUnflooded)+' / '+n(b.julyResidual.publishedUnflooded)+'.</p>':''
 return '<h3>'+esc(p.label)+' · '+esc(p.orbit)+'</h3><p>'+esc(p.start)+' to '+esc(p.end)+'</p><p>Window '+n(p.window)+' cells. In footprint '+n(p.inFootprint)+'. Not acquired '+n(p.notAcquired)+'.</p><p>Excluded among published flood zeros <strong>'+n(p.excludedAmongUnflooded)+' / '+n(p.publishedUnflooded)+'</strong> (archived rounded share '+esc(p.excludedShareRounded)+').</p>'+july+'<p>Unreadable '+n(p.unreadable)+' / '+n(p.inFootprint)+' valid exclusion cells. Excluded and flood code 1: '+n(p.excludedAndFlooded)+'. Excluded stored as nodata: '+n(p.excludedNodata)+'.</p><p>Observed water '+n(p.observedWater)+', of which flood code 1 is '+n(p.waterWithFloodCode)+' and water-layer only is '+n(p.waterLayerOnly)+'. Water-layer only is not the reference-mask count.</p><p>Demo label observed dry '+n(p.observedDry)+'. That label can include a missing flood or water code. It does not establish dry ground.</p><p>Reference mask '+esc(p.referenceVintage)+' '+esc(p.referenceVersion)+'. Used in these state counts: no. Ensemble product version: '+esc(p.ensembleProductVersion)+'.</p><p>Overlap conflicts, exclusion '+n(p.overlapExclusion)+', flood '+n(p.overlapFlood)+'. Water-layer overlap was not recorded.</p><p>Nominal 20 m cell area for the excluded-among-unflooded count: '+esc(p.nominalKm2)+' km2. Not a surveyed area.</p><h3>Slices</h3><ul>'+slices+'</ul><h3>Four tags</h3><div class="stack">'+tags+'</div><h3>Limits</h3><ul>'+caveats+'</ul><p><button id="bekiJson" type="button">Archival JSON</button> <button id="bekiCsv" type="button">Archival CSV</button></p>'
}
function unavailableBeki(b){
 const tags=Object.entries(b.tags||{}).map(([k,v])=>'<div><h3>'+esc(k)+'</h3><p>'+esc(v)+'</p></div>').join('')
 const detail=(b.blockers&&b.blockers[0]&&b.blockers[0].detail)||''
 return '<p><strong>Archival counts unavailable</strong> · scientific clearance not granted</p><p>'+esc(b.notice)+'</p><p>Reason: '+esc(b.reason)+'.</p><p>'+esc(detail)+'</p><h3>Four tags</h3><div class="stack">'+tags+'</div><p>A missing adapter is not a dry reading and is not a flood measurement.</p>'
}
function paintBeki(id,keepFocus){
 const b=atlas.beki
 if(b.status==='unavailable'){
  $('title').textContent='Beki archival counts'
  $('body').innerHTML=unavailableBeki(b)
  return
 }
 const p=b.passes.find(q=>q.id===id)||b.passes.find(q=>q.id===b.focus)
 const live=bekiPassHtml(p)
 if($('bekiPass')&&$('bekiLive')){
  $('bekiPass').value=p.id
  $('bekiLive').innerHTML=live
  bindBekiExports(b)
  if(keepFocus) $('bekiPass').focus()
  return
 }
 const opts=b.passes.map(q=>'<option value="'+q.id+'"'+(q.id===p.id?' selected':'')+'>'+esc(q.label)+'</option>').join('')
 $('title').textContent='Beki archival counts'
 $('body').innerHTML='<p><strong>Archival derived counts</strong> · separate from the synthetic grid · contract '+esc(b.contract)+' · scientific clearance not granted</p><p>'+esc(b.notice)+'</p><p>Data, Interpretation, Situated knowledge and Speculation stay separate. The last two were not collected.</p><p>Codes 0, 1 and 255 are inferred. 255 is missing and is not zero. The product manual was not obtained.</p><label>Pass<select id="bekiPass">'+opts+'</select></label><div id="bekiLive" aria-live="polite">'+live+'</div>'
 $('bekiPass').onchange=e=>paintBeki(e.target.value,true)
 bindBekiExports(b)
}
function openBeki(id){paintBeki(id,false);if(!dialog.open)dialog.showModal()}
on('beki',()=>openBeki(atlas.beki.focus))
on('export',()=>{
 openPanel('Export evidence','<p>Synthetic grid and archival Beki counts are separate files. '+pass.date+' · MIT for the grid.</p><h3>Synthetic grid</h3><p><button id="json">Cell JSON</button> <button id="csv">Grid CSV</button> <button id="print">Print pair</button></p><h3>Archival Beki counts</h3><p><button id="bekiJson" type="button">Archival JSON</button> <button id="bekiCsv" type="button">Archival CSV</button></p>')
 on('json',()=>save('synthetic-cell.json','application/json',JSON.stringify(selected(),null,2)))
 on('csv',()=>save('synthetic-grid.csv','text/csv','synthetic,date,row,col,E,F,W,coverage,state,reason,metres,version,license\n'+[...pass.cells].map((k,i)=>[true,pass.date,1+Math.floor(i/w),1+i%w,...classes[k].raw,classes[k].state||'unresolved',classes[k].reason,20,atlas.version,'MIT'].join(',')).join('\n')))
 on('print',()=>{dialog.close();window.print()})
 on('bekiJson',()=>save('beki-archival.json','application/json',JSON.stringify(atlas.beki,null,2)))
 on('bekiCsv',()=>save('beki-archival.csv','text/csv',bekiCsv()))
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
