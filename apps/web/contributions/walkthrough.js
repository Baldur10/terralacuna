'use strict'
const $=id=>document.getElementById(id)
const state={text:'',tag:'Interpretation',kind:'annotation',precision:'bundle',consent:false}
function announce(){
  $('consentState').textContent=state.consent
    ? 'Consent is recorded for this page only. Nothing is submitted.'
    : 'Consent is not given. The draft is private to this page.'
}
function readForm(){
  state.kind=$('kind').value
  state.tag=(document.querySelector('input[name=tag]:checked')||{}).value||'Interpretation'
  state.text=$('text').value
  state.precision=$('precision').value
  state.consent=$('consent').checked
  announce()
}
$('consent').onchange=readForm
$('preview').onclick=()=>{
  readForm()
  const box=$('previewOut')
  box.hidden=false
  box.innerHTML='<h3>Local preview</h3><p>Audience: this page only. Attribution: anonymous local draft. Precision: '+
    (state.precision==='case'?'case label':'bundle only')+
    '. Rights: not published. Retention: until withdraw or reload. Withdrawal: the button below clears the preview.</p><p><strong>'+
    state.tag+'</strong> · '+state.kind+'</p><p>'+
    String(state.text).replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]))+
    '</p><p>Service disabled. No network request was made. Scientific clearance is not granted.</p>'
  $('appeal').disabled=false
}
$('withdraw').onclick=()=>{
  $('text').value=''
  $('consent').checked=false
  $('previewOut').hidden=true
  $('previewOut').innerHTML=''
  $('appeal').disabled=true
  readForm()
  $('consentState').textContent='Draft withdrawn. Consent is not given. The draft is private to this page.'
}
$('appeal').onclick=()=>{
  $('consentState').textContent='Appeal recorded on this page only. No reviewer service is running.'
}
announce()
