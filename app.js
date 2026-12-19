'use strict';
const $ = selector => document.querySelector(selector);
const $$ = selector => [...document.querySelectorAll(selector)];
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
$('#year').textContent = new Date().getFullYear();

// Preserve links from the previous single-page site.
if(document.body.classList.contains('page-index')){
  const legacy=new Map('about approach programs themes research collaborators projects events innovations publications news team impact contact'.split(' ').map(id=>[id,id]));
  legacy.set('involved','get-involved');
  const route=()=>{const target=legacy.get(location.hash.slice(1));if(target)location.replace(target+'.html')};
  route();
  window.addEventListener('hashchange',route);
}

// Navigation remains ordinary page links. Adjacent buttons open submenus.
const hamburger = $('.hamburger');
const nav = $('#nav');
function toggle(button, open) {
  button.setAttribute('aria-expanded', open);
  const panel = document.getElementById(button.getAttribute('aria-controls'));
  if (button === hamburger) panel.classList.toggle('open', open);
  else panel.hidden = !open;
}
function closeDrops(except) {
  $$('.drop').forEach(b => { if (b !== except) toggle(b,false); });
}
hamburger.onclick = () => {
  closeDrops();
  toggle(hamburger,!nav.classList.contains('open'));
};
$$('.drop').forEach(button => {
  button.onclick = () => {
    closeDrops(button);
    toggle(button, button.getAttribute('aria-expanded') !== 'true');
  };
  button.onkeydown = event => {
    if (event.key === 'ArrowDown') {
      event.preventDefault();
      closeDrops(button);
      toggle(button,true);
      button.nextElementSibling.firstElementChild.focus();
    }
  };
});
function closeNavigation(){
  closeDrops();
  toggle(hamburger,false);
}
document.addEventListener('click', event => {
  if (!event.target.closest('.drop')) closeNavigation();
}, {capture:false});
hamburger.addEventListener('click', e=>e.stopPropagation());
document.addEventListener('focusin', e => {
  if(!e.target.closest('header')) closeNavigation();
  else if(!e.target.closest('.dropdown, .drop')) closeDrops();
});
document.addEventListener('keydown', e => {
  if(e.key!=='Escape')return;
  const opened=$('.drop[aria-expanded="true"]');
  if(opened){closeDrops(); opened.focus();}
  else if(nav.classList.contains('open')){closeNavigation(); hamburger.focus();}
});
window.addEventListener('pageshow',closeNavigation);
matchMedia('(max-width: 1130px)').addEventListener('change',closeNavigation);

if ($('.hero')) {
  const film=$('.hero video'), hero=$('.hero'), motion=$('#motion');
  const slides=$$('.slide');
  let index=0, paused=reduced||!!navigator.connection?.saveData;
  function playState() {
    motion.hidden=index!==0 || !!film.error;
    motion.setAttribute('aria-label',paused?'Play background video':'Pause background video');
    motion.classList.toggle('paused',paused);
    if(paused||index!==0||document.hidden){film.pause();return}
    if(!film.getAttribute('src'))film.src='assets/terraces.mp4';
    film.muted=true;
    film.play().catch(()=>{
      if(index===0&&!document.hidden){paused=true;playState();}
    });
  }
  function openSlide(n){
    index=(n+slides.length)%slides.length;
    slides.forEach((el,i)=>el.hidden=i!==index);
    const selected=slides[index];
    film.hidden=index!==0;
    hero.dataset.photo=selected.dataset.photo;
    $('#current').textContent=String(index+1).padStart(2,'0');
    $('.track i').style.transform='translateX('+index*100+'%)';
    if(!reduced) selected.animate([{opacity:0,transform:'translateY(7px)'},{opacity:1,transform:'none'}],{duration:280});
    playState();
  }
  motion.onclick=()=>{paused=!paused;playState()};
  $('.prev').onclick=()=>openSlide(index-1);
  $('.next').onclick=()=>openSlide(index+1);
  document.addEventListener('visibilitychange',playState);
  film.onerror=()=>{motion.hidden=true;film.hidden=true};
  playState();
}

$$('[data-filter]').forEach(b=>b.onclick=()=>{
  const selected=b.dataset.filter;
  $$('[data-filter]').forEach(other=>other.setAttribute('aria-pressed',b===other));
  $$('[data-group]').forEach(el=>el.hidden=selected!=='all'&&el.dataset.group!==selected);
  const empty=$('#no-results');
  if(empty) {
    empty.hidden=!!$('[data-group]:not([hidden])');
    if($('.map'))empty.textContent='No '+(selected==='all'?'':selected.toLowerCase()+' ')+'projects are listed on the map yet.';
  }
});

if ($('.map')) {
  const view=$('.viewport'), chart=$('.graphic'), [plus,minus]=$$('.zoom button');
  let k=1;
  function zoom(step){
    const prev=k;
    k=Math.max(1,Math.min(3,k+step));
    const x=(view.scrollLeft+view.clientWidth/2)*k/prev;
    const y=(view.scrollTop+view.clientHeight/2)*k/prev;
    chart.style.width=k*100+'%';
    view.scrollLeft=x-view.clientWidth/2;
    view.scrollTop=y-view.clientHeight/2;
    plus.disabled=k===3;
    minus.disabled=k===1;
  }
  plus.onclick=()=>zoom(.5);
  minus.onclick=()=>zoom(-.5);
  if(!reduced){
    const values=$$('.numbers strong').map(el=>[el,Number(el.textContent)]);
    const start=performance.now();
    function count(t){
      const ratio=Math.max(0,Math.min(1,(t-start)/900));
      values.forEach(([el,n])=>el.textContent=Math.round(n*(1-(1-ratio)**3)).toLocaleString());
      if(ratio<1)requestAnimationFrame(count);
    }
    requestAnimationFrame(count);
  }
}

if($('dialog')){
  const dialog=$('dialog'),items=$$('.gallery-item');
  let current=0;
  function show(i){
    current=(i+items.length)%items.length;
    const img=items[current].querySelector('img').cloneNode();
    $('#full-image').replaceChildren(img);
    $('#caption').textContent=img.alt+' · '+(current+1)+' / '+items.length;
    if (!dialog.open)dialog.showModal();
  }
  items.forEach((item,i)=>item.onclick=event=>{event.preventDefault();show(i)});
  $('.dismiss').onclick=()=>dialog.close();
  $('.prev').onclick=()=>show(current-1);
  $('.next').onclick=()=>show(current+1);
  dialog.onkeydown=e=>{
    if(e.key==='ArrowLeft')show(current-1);
    if(e.key==='ArrowRight')show(current+1);
  };
  dialog.onclick=e=>{
    if(e.target!==dialog)return;
    const r=dialog.getBoundingClientRect();
    if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();
  };
}

const form=$('#inquiry');
if(form) {
  const fields=form.elements, out=$('output'), mail=form.getAttribute('action');
  const subject=new URLSearchParams(location.search).get('subject');
  if(subject) fields.subject.value=subject.slice(0,130);
  function message(){
    return fields.message.value.trim()+'\n\n'+fields.sender.value.trim()+'\n'+fields.reply.value.trim();
  }
  form.onsubmit=e=>{
    e.preventDefault();
    location.href=mail+'?subject='+encodeURIComponent('NCAICR — '+fields.subject.value)+'&body='+encodeURIComponent(message());
    out.textContent='If your email app did not open, copy your message and email it to '+mail.slice(7)+'.';
  };
  $('#copy').onclick=async()=>{
    const text=fields.subject.value+'\n\n'+message();
    try {
      await navigator.clipboard.writeText(text);
      out.textContent='Message copied. Send it to '+mail.slice(7)+'.';
    } catch {
      const area=document.createElement('textarea');
      area.value=text; area.readOnly=true;area.setAttribute('aria-label','Copy this draft');
      out.replaceChildren(area); area.select();
    }
  };
}
