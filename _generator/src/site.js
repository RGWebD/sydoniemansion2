/* site.js: effects toolkit, no libraries. Every effect is off/instant under reduced motion. */
(()=>{const $=(s,c=document)=>c.querySelector(s),$$=(s,c=document)=>[...c.querySelectorAll(s)];
const RM=matchMedia('(prefers-reduced-motion: reduce)').matches,root=document.documentElement;
if(!RM)root.classList.add('js');
/* opening (home only, once per session, click/Esc/any key skips) */
const it=$('.intro');let introActive=false;const heroImg=$('.hero-bg img');
const heroReady=heroImg?(heroImg.decode?heroImg.decode().catch(()=>{}):Promise.resolve()):Promise.resolve();
if(it){let seen=false;try{seen=sessionStorage.getItem('rgIntro')}catch(e){}
 if(RM||seen){it.remove();document.dispatchEvent(new Event('intro:done'))}else{introActive=true;try{sessionStorage.setItem('rgIntro','1')}catch(e){}it.hidden=false;document.body.style.overflow='hidden';root.classList.add('intro-on');
  let done=false,skipped=false,gone=false;const t0=performance.now();
  const finish=()=>{if(gone)return;gone=true;it.style.display='none';it.remove();document.body.style.overflow='';
    requestAnimationFrame(()=>requestAnimationFrame(()=>{root.classList.remove('intro-on');document.dispatchEvent(new Event('intro:done'))}))};
  const wipe=()=>{if(done)return;done=true;it.classList.add('go');let ended=false;
    const onEnd=e=>{if(ended||e.target!==it.querySelector('.intro-a'))return;if(e.type==='transitionend'&&e.propertyName!=='clip-path'&&e.propertyName!=='transform')return;ended=true;finish()};
    const ln=it.querySelector('.intro-line');if(ln&&it.classList.contains('intro-pour'))ln.addEventListener('transitionend',e=>{if(ended||e.propertyName!=='transform')return;ended=true;finish()});
    it.addEventListener('transitionend',onEnd);it.addEventListener('animationend',onEnd);
    setTimeout(finish,1150)};
  const end=()=>{if(done)return;clearTimeout(t);
    const cap=new Promise(r=>setTimeout(r,skipped?600:Math.max(0,9000-(performance.now()-t0))));
    Promise.race([heroReady,cap]).then(wipe)};
  const t=setTimeout(end,1500);const skip=()=>{skipped=true;end()};it.addEventListener('click',skip);addEventListener('keydown',skip,{once:true})}}
$$('[data-year]').forEach(e=>e.textContent=new Date().getFullYear());
/* split text */
$$('.split').forEach(h=>{const walk=n=>{[...n.childNodes].forEach(c=>{if(c.nodeType===3&&c.textContent.trim()){const f=document.createDocumentFragment();c.textContent.split(/(\s+)/).forEach((t,i)=>{if(/^\s+$/.test(t)||!t){f.append(t);return}const w=document.createElement('span');w.className='w';const s=document.createElement('span');s.textContent=t;s.style.transitionDelay=(i*0.03)+'s';w.append(s);f.append(w)});c.replaceWith(f)}else if(c.nodeType===1&&c.tagName!=='BR')walk(c)})};walk(h)});
/* reveals + counters */
const count=el=>{const to=parseFloat(el.dataset.to),dec=(el.dataset.to.split('.')[1]||'').length;if(RM){el.textContent=el.dataset.to;return}const t0=performance.now(),d=1600;const step=t=>{const p=Math.min(1,(t-t0)/d),e=1-Math.pow(1-p,3);el.textContent=(to*e).toFixed(dec);if(p<1)requestAnimationFrame(step);else el.textContent=el.dataset.to};requestAnimationFrame(step)};
const io=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){e.target.classList.add('in');$$('.count',e.target).forEach(count);io.unobserve(e.target)}}),{rootMargin:'0px 0px -8% 0px'});
$$('.rv,.split,.stat').forEach(e=>{if(RM){e.classList.add('in');$$('.count',e).forEach(count);return}
  if(introActive&&e.closest('.hero')){document.addEventListener('intro:done',()=>io.observe(e),{once:true});return}
  io.observe(e)});
/* nav, progress, parallax */
const nav=$('.nav'),par=$('[data-par]'),tl=$('[data-tl]');
const onS=()=>{const y=scrollY,h=root.scrollHeight-innerHeight;root.style.setProperty('--p',h>0?y/h:0);nav&&nav.classList.toggle('is-solid',y>60);if(tl){const r=tl.getBoundingClientRect();tl.style.setProperty('--tl',Math.max(0,Math.min(1,(innerHeight*.7-r.top)/r.height)))}if(par&&!RM&&y<innerHeight*1.2)par.style.transform=`translate3d(0,${y*0.25}px,0)`};
addEventListener('scroll',onS,{passive:true});onS();
/* burger */
const bg=$('.burger'),mn=$('#mnav');if(bg&&mn)bg.addEventListener('click',()=>{const o=bg.getAttribute('aria-expanded')!=='true';bg.setAttribute('aria-expanded',o);mn.hidden=!o;nav.classList.add('is-solid')});
/* tilt + magnetic (pointer devices only) */
if(!RM&&matchMedia('(hover:hover)').matches){
 $$('.tilt').forEach(c=>{c.addEventListener('pointermove',e=>{const r=c.getBoundingClientRect(),x=(e.clientX-r.left)/r.width-.5,y=(e.clientY-r.top)/r.height-.5;c.style.transform=`perspective(900px) rotateY(${x*7}deg) rotateX(${-y*7}deg) translateY(-4px)`});c.addEventListener('pointerleave',()=>c.style.transform='')});
 $$('.mag').forEach(b=>{b.addEventListener('pointermove',e=>{const r=b.getBoundingClientRect();b.style.transform=`translate(${(e.clientX-r.left-r.width/2)*.18}px,${(e.clientY-r.top-r.height/2)*.25}px)`});b.addEventListener('pointerleave',()=>b.style.transform='')});}
/* reviews carousel autoplay, pauses on hover/focus */
$$('[data-car]').forEach(c=>{if(RM)return;let p=false;c.addEventListener('pointerenter',()=>p=true);c.addEventListener('pointerleave',()=>p=false);c.addEventListener('focusin',()=>p=true);c.addEventListener('focusout',()=>p=false);
 setInterval(()=>{if(p||!c.children.length)return;const w=c.children[0].getBoundingClientRect().width+22;c.scrollTo({left:c.scrollLeft+w>=c.scrollWidth-c.clientWidth+4?0:c.scrollLeft+w,behavior:'smooth'})},5200)});
/* lightbox */
const lb=$('.lb'),its=$$('.g-it');let cur=0,last=null;
const show=i=>{cur=(i+its.length)%its.length;$('img',lb).src=its[cur].dataset.full;$('img',lb).alt=$('img',its[cur]).alt||''};
const close=()=>{lb.hidden=true;document.body.style.overflow='';last&&last.focus()};
if(lb&&its.length){its.forEach((b,i)=>b.addEventListener('click',()=>{last=b;show(i);lb.hidden=false;document.body.style.overflow='hidden';$('.lb-x',lb).focus()}));
 $('.lb-x',lb).onclick=close;$('.lb-p',lb).onclick=()=>show(cur-1);$('.lb-n',lb).onclick=()=>show(cur+1);
 addEventListener('keydown',e=>{if(lb.hidden)return;if(e.key==='Escape')close();if(e.key==='ArrowLeft')show(cur-1);if(e.key==='ArrowRight')show(cur+1);if(e.key==='Tab'){const f=$$('button',lb),i=f.indexOf(document.activeElement);e.preventDefault();f[(i+(e.shiftKey?-1:1)+f.length)%f.length].focus()}});
 let sx=0;lb.addEventListener('touchstart',e=>sx=e.touches[0].clientX,{passive:true});lb.addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>50)show(cur+(d<0?1:-1))})}
/* live open/closed badge in the business time zone */
const S=window.SITE||{},st=$('[data-hours]');
if(st&&S.hours){const upd=()=>{if(S.hours==='24/7'){st.textContent='Open 24/7';st.className='status open';return}
 const now=new Date(new Date().toLocaleString('en-US',{timeZone:S.tz})),d=['Su','Mo','Tu','We','Th','Fr','Sa'][now.getDay()],m=now.getHours()*60+now.getMinutes();
 const h=S.hours.find(x=>x[0]===d),tm=s=>{const[a,b]=s.split(':');return a*60+ +b};const open=h&&m>=tm(h[1])&&m<tm(h[2]);st.textContent=open?'Open now':'Closed now';st.className='status'+(open?' open':'')};upd();setInterval(upd,60000)}
/* preview tab */
const pt=$('.preview-tab');if(pt){try{if(sessionStorage.getItem('pvHide'))pt.classList.add('gone')}catch(e){}$('button',pt).onclick=()=>{pt.classList.add('gone');try{sessionStorage.setItem('pvHide','1')}catch(e){}}}
/* demo form: preview mode sends nothing */
$$('form[data-mode]').forEach(f=>f.addEventListener('submit',e=>{e.preventDefault();const n=$('.form-note',f);
 if(f.dataset.mode==='mailto'&&f.dataset.to){const d=new FormData(f);location.href=`mailto:${f.dataset.to}?subject=${encodeURIComponent('Website message from '+d.get('name'))}&body=${encodeURIComponent(d.get('msg')+'\n\n'+d.get('name')+' '+d.get('phone'))}`}else{n.hidden=false}}));
})();

/* Sydonie signature: settings switch inside the arch; band parallax */
(()=>{const RM=matchMedia('(prefers-reduced-motion: reduce)').matches;
document.querySelectorAll('[data-arch]').forEach(a=>{const tabs=[...a.querySelectorAll('.sm-arch-tab')],ims=[...a.querySelectorAll('.sm-arch-img')],txs=[...a.querySelectorAll('.sm-arch-txt')];let cur=0,user=false,vis=false;
 ims.forEach(d=>{const i=d.querySelector('img');if(i){i.loading='eager'}});
 const go=i=>{cur=(i+tabs.length)%tabs.length;[tabs,ims,txs].forEach(l=>l.forEach((e,j)=>e.classList.toggle('on',j===cur)));tabs.forEach((t,j)=>t.setAttribute('aria-pressed',j===cur?'true':'false'))};
 tabs.forEach((t,i)=>t.addEventListener('click',()=>{user=true;go(i)}));
 a.addEventListener('keydown',e=>{const k=tabs.indexOf(document.activeElement);if(k<0)return;if(e.key==='ArrowRight'||e.key==='ArrowDown'){e.preventDefault();user=true;go(k+1);tabs[cur].focus()}if(e.key==='ArrowLeft'||e.key==='ArrowUp'){e.preventDefault();user=true;go(k-1);tabs[cur].focus()}});
 new IntersectionObserver(es=>es.forEach(e=>vis=e.isIntersecting),{threshold:.3}).observe(a);
 if(!RM)setInterval(()=>{if(!user&&vis&&!document.hidden)go(cur+1)},5200)});
const bands=[...document.querySelectorAll('[data-par2]')];if(!RM&&bands.length){const f=()=>{bands.forEach(b=>{const r=b.parentElement.getBoundingClientRect();if(r.bottom<0||r.top>innerHeight)return;const p=(r.top+r.height/2-innerHeight/2)/innerHeight;b.style.transform='translate3d(0,'+(p*-60).toFixed(1)+'px,0)'})};addEventListener('scroll',f,{passive:true});f()}
})();
