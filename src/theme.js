/* MIDAS theme preference. Run before the first stylesheet is painted. */
(() => {
 "use strict";
 const key="midas.theme";
 const root=document.documentElement;
 const valid=value=>["system","light","dark"].includes(value)?value:"system";
 let stored=null;
 try{stored=window.localStorage.getItem(key);}catch{}
 let preference=valid(stored);
 const media=window.matchMedia("(prefers-color-scheme: dark)");
 const resolve=()=>preference==="system"?(media.matches?"dark":"light"):preference;
 let control,button,menu;
 const labels={system:"Sistema",light:"Claro",dark:"Oscuro"};
 function apply(){
  const theme=resolve();
  root.dataset.theme=theme;
  root.dataset.themePreference=preference;
  const meta=document.querySelector('meta[name="theme-color"]');
  if(meta)meta.content=theme==="dark"?"#111923":"#ffffff";
  if(!button)return;
  button.title="Tema: "+labels[preference]+" · "+labels[theme];
  button.setAttribute("aria-label","Cambiar tema. "+button.title);
  for(const input of menu.querySelectorAll('input[name="midas-theme"]'))input.checked=input.value===preference;
 }
 function choose(value){
  preference=valid(value);
  try{
   if(preference==="system")window.localStorage.removeItem(key);
   else window.localStorage.setItem(key,preference);
  }catch{}
  apply();
 }
 function close(restore=false){
  if(!menu)return;
  menu.hidden=true;button.setAttribute("aria-expanded","false");
  if(restore)button.focus({preventScroll:true});
 }
 function mount(){
  control=document.getElementById("midas-theme-control");
  button=document.getElementById("midas-theme-button");
  menu=document.getElementById("midas-theme-menu");
  if(!control||!button||!menu)return;
  button.addEventListener("click",()=>{
   if(!menu.hidden){close();return;}
   menu.hidden=false;button.setAttribute("aria-expanded","true");
   menu.querySelector("input:checked")?.focus({preventScroll:true});
  });
  menu.addEventListener("change",event=>{
   const input=event.target;
   if(input.name!=="midas-theme")return;
   choose(input.value);
   close(true);
  });
  document.addEventListener("pointerdown",event=>{
   if(!control.contains(event.target))close();
  });
  document.addEventListener("keydown",event=>{
   if(event.key==="Escape"&&!menu.hidden){event.preventDefault();close(true);}
  });
  control.addEventListener("focusout",event=>{
   if(event.relatedTarget&&!control.contains(event.relatedTarget))close();
  });
  control.hidden=false;
  apply();
 }
 apply();
 if(media.addEventListener)media.addEventListener("change",()=>{if(preference==="system")apply();});
 else media.addListener(()=>{if(preference==="system")apply();});
 window.addEventListener("storage",event=>{
  if(event.key===key||event.key===null){preference=valid(event.newValue);apply();}
 });
 if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",mount,{once:true});
 else mount();
})();
