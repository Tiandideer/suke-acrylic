(()=>{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],calm=matchMedia("(prefers-reduced-motion:reduce)").matches;
// Menu
const bur=$(".burger"),menu=$("#menu"),drop=$(".drop"),mega=$("#mega");
const setD=o=>{mega.classList.toggle("open",o);drop.setAttribute("aria-expanded",o)},setM=o=>{menu.classList.toggle("open",o);bur.setAttribute("aria-expanded",o);document.body.style.overflow=o?"hidden":""};
bur.onclick=()=>setM(!menu.classList.contains("open"));drop.onclick=()=>setD(!mega.classList.contains("open"));
addEventListener("keydown",e=>{if(e.key==="Escape"){if(mega.classList.contains("open")){setD(false);drop.focus()}setM(false)}});document.addEventListener("click",e=>{if(!e.target.closest(".nav"))setD(false)});
// Hero video: small file on phones, none when the visitor asked for less data or motion
const v=$(".hero video");if(v){const b=$(".vbtn"),slow=navigator.connection&&navigator.connection.saveData;const load=()=>{if(!v.src)v.src=innerWidth<800?v.dataset.sm:v.dataset.lg};
const sync=()=>{b.classList.toggle("off",v.paused);b.setAttribute("aria-label",v.paused?"Play video":"Pause video")};let held=calm||slow;b.hidden=false;sync();v.onplay=v.onpause=sync;b.onclick=()=>{load();if(v.paused){held=false;v.play()}else{held=true;v.pause()}};
if(!held){load();v.play().catch(()=>{})}new IntersectionObserver(([x])=>{if(held||!v.src)return;x.isIntersecting?v.play().catch(()=>{}):v.pause()}).observe(v)}
// Light lab: scroll picks the sheet
const lab=$(".lab");if(lab){const st=$(".stage"),steps=$$(".step"),L=[["0px",0,1],["5px",4,1],["11px",8,1.05],["19px",46,1.35],["38px",93,1.3]];let cur=-1;
const sh=$(".sheet"),inn=$(".leds.in"),fit=()=>{inn.style.cssText=`inset:auto;left:${-sh.offsetLeft}px;top:${-sh.offsetTop}px;width:${st.clientWidth}px;height:${st.clientHeight}px`};fit();addEventListener("resize",fit);
const run=()=>{const r=lab.getBoundingClientRect(),i=Math.max(0,Math.min(4,Math.floor(-r.top/(r.height-innerHeight)*5)));if(i===cur)return;cur=i;steps.forEach((s,k)=>s.classList.toggle("on",k===i));st.dataset.i=i;["--b","--v","--l"].forEach((p,k)=>st.style.setProperty(p,L[i][k]))};addEventListener("scroll",run,{passive:true});addEventListener("resize",run);run()}
// Statement words
const w=$(".words");if(w&&!calm){const t=w.textContent.split(" ");w.innerHTML=t.map(x=>`<span>${x}</span>`).join(" ");const sp=$$("span",w),f=()=>{const r=w.getBoundingClientRect(),p=(innerHeight*.88-r.top)/(innerHeight*.55);sp.forEach((s,i)=>s.classList.toggle("on",i/sp.length<p))};addEventListener("scroll",f,{passive:true});f()}
// Orbit
const ring=$(".ring");if(ring){const im=$$("img",ring);let a=0,last=0,vis=false;const place=()=>{const W=ring.clientWidth,H=ring.clientHeight,rx=W<700?W*.55:W*.39,ry=H*.36;im.forEach((m,i)=>{const t=a+i/im.length*6.2832,d=(Math.sin(t)+1)/2;m.style.transform=`translate(${Math.cos(t)*rx}px,${Math.sin(t)*ry}px) scale(${.55+d*.5})`})};
const tick=n=>{if(!vis)return;a+=Math.min(50,n-last)*.00011;last=n;place();requestAnimationFrame(tick)};place();addEventListener("resize",place);
if(!calm){new IntersectionObserver(([x])=>{const was=vis;vis=x.isIntersecting;if(vis&&!was){last=performance.now();requestAnimationFrame(tick)}}).observe(ring);const s=$(".swap"),k=$$("i",s);let i=0;s.classList.add("run");k[0].classList.add("on");setInterval(()=>{k[i].classList.remove("on");i=(i+1)%k.length;k[i].classList.add("on")},2400)}}
// Weight calculator
const c=$("#calc");if(c){const n=x=>x.toLocaleString("en-AU",{maximumFractionDigits:x<100?1:0}),f=()=>{const g=k=>+c.elements[k].value||0,k=g("w")*g("l")*g("t")*g("d")/1e6;$("#r1").textContent=n(k)+" kg";$("#r2").textContent=n(k*g("q"))+" kg";$("#r3").textContent=k?Math.floor(1000/k).toLocaleString("en-AU"):"–"};c.oninput=f;c.onsubmit=e=>e.preventDefault();f()}
// Quote form: fills in the visitor's own email or WhatsApp
const q=$("#quote");if(q){const u=new URLSearchParams(location.search);[["type","Request"],["product","Product"]].forEach(([p,n])=>{const s=q.elements[n],x=u.get(p);if(x&&[...s.options].some(o=>o.value===x))s.value=x});
q.onsubmit=e=>{e.preventDefault();const t=$$("select,input,textarea",q).filter(x=>x.value).map(x=>`${x.name}: ${x.tagName==="SELECT"?x.selectedOptions[0].text:x.value}`).join("\n"),wa=e.submitter&&e.submitter.value==="wa";
if(wa)window.open(`https://wa.me/${q.dataset.wa}?text=${encodeURIComponent(t)}`,"_blank","noopener");else location.href=`mailto:${q.dataset.mail}?subject=${encodeURIComponent("Website enquiry: "+q.elements.Request.selectedOptions[0].text)}&body=${encodeURIComponent(t)}`}}
})();
