import {readPageContext} from '../midas-ai/retrieval.mjs?v=202611280004';
const button = document.getElementById('ai-launcher');
const panel = document.getElementById('ai-panel');
const close = document.getElementById('ai-close');
const frame = document.getElementById('ai-frame');
function publishContext(requestId=null){
  frame.contentWindow?.postMessage({type:'midas-ai-page-context',requestId,context:readPageContext(location.href)},location.origin);
}
window.addEventListener('message',event=>{
  if(event.origin!==location.origin||event.source!==frame.contentWindow||event.data?.type!=='midas-ai-context-request'||!Number.isSafeInteger(event.data.requestId))return;
  publishContext(event.data.requestId);
});
frame.addEventListener('load',()=>publishContext());
window.addEventListener('popstate',()=>publishContext());
function startAssistant(){
  if(!frame.getAttribute('src')){
    frame.loading='eager';
    frame.setAttribute('src','./midas-ai/index.html?v=202611300001');
  }
}
function setOpen(open) {
  panel.hidden = !open;
  button.setAttribute('aria-expanded', String(open));
  if (open) {
    startAssistant();
    publishContext();close.focus();
  } else button.focus();
}
button.addEventListener('click', () => setOpen(panel.hidden));
close.addEventListener('click', () => setOpen(false));
document.addEventListener('keydown', event => { if (event.key === 'Escape' && !panel.hidden) setOpen(false); });

// Start after the main page loads, without a manual activation step.
if(document.readyState==='complete')startAssistant();
else window.addEventListener('load',startAssistant,{once:true});
