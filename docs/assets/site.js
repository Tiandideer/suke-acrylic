(()=>{const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)],calm=matchMedia("(prefers-reduced-motion:reduce)").matches;
// Menu
const bur=$(".burger"),menu=$("#menu"),dds=$$(".dd").map(d=>({d,b:$(".drop",d),p:$(".mega,.langs",d)}));
const setD=(x,o)=>{x.p.classList.toggle("open",o);x.b.setAttribute("aria-expanded",o)},shut=y=>dds.forEach(x=>x!==y&&setD(x,false)),setM=o=>{menu.classList.toggle("open",o);bur.setAttribute("aria-expanded",o);document.body.style.overflow=o?"hidden":""};
bur.onclick=()=>setM(!menu.classList.contains("open"));
// Hover opens on desktop. "Products" is also a link: a click goes to the list, a first tap or the down arrow opens the menu
const wide=matchMedia("(hover:hover) and (min-width:1001px)");dds.forEach(x=>{let t,at=0;x.d.addEventListener("pointerenter",e=>{if(!wide.matches||e.pointerType!=="mouse")return;clearTimeout(t);t=setTimeout(()=>{shut(x);setD(x,true);at=Date.now()},70)});x.d.addEventListener("pointerleave",e=>{if(!wide.matches||e.pointerType!=="mouse")return;clearTimeout(t);t=setTimeout(()=>setD(x,false),220)});x.b.onclick=e=>{clearTimeout(t);const o=x.p.classList.contains("open");if(x.b.href&&innerWidth>1000&&(wide.matches||o))return;e.preventDefault();if(o&&Date.now()-at<600)return;shut(x);setD(x,!o)}});
dds.forEach(x=>x.b.addEventListener("keydown",e=>{if(e.key==="ArrowDown"){e.preventDefault();shut(x);setD(x,true);$("a",x.p).focus()}}));
addEventListener("keydown",e=>{if(e.key==="Escape"){const x=dds.find(x=>x.p.classList.contains("open"));if(x){setD(x,false);x.b.focus()}else setM(false)}});document.addEventListener("click",e=>{if(!e.target.closest(".dd"))shut()});
// Changing language keeps the page, the address extras and the place on the page
const T={es:["Copiada","Seleccione y copie la dirección","Reproducir vídeo","Pausar vídeo"],fr:["Copiée","Sélectionnez et copiez l’adresse","Lire la vidéo","Mettre la vidéo en pause"],ja:["コピーしました","アドレスを選択してコピーしてください","動画を再生","動画を一時停止"],zh:["已复制","请手动选择并复制","播放视频","暂停视频"]}[document.documentElement.lang.slice(0,2)]||["Copied","Select and copy the address","Play video","Pause video"];
const blocks=()=>[...$("main").children,$(".foot")];
$$(".langs a").forEach(a=>a.addEventListener("click",()=>{const b=blocks();let i=b.findIndex(x=>x.getBoundingClientRect().bottom>80);if(i<0)i=b.length-1;const r=b[i].getBoundingClientRect();try{sessionStorage.setItem("place",JSON.stringify([i,(80-r.top)/r.height,Date.now()]))}catch{}if(location.search&&!a.search)a.search=location.search}));
try{const p=JSON.parse(sessionStorage.getItem("place")||"null");sessionStorage.setItem("place","null");if(p&&Date.now()-p[2]<15000&&(p[0]>0||p[1]>.05)){const go=()=>{const x=blocks()[p[0]];if(!x)return;const r=x.getBoundingClientRect();scrollTo({top:scrollY+r.top+p[1]*r.height-80,behavior:"instant"})};const end=Date.now()+2500;let on=true;["wheel","touchstart","keydown","pointerdown"].forEach(e=>addEventListener(e,()=>on=false,{once:true,passive:true}));const hold=()=>{if(!on||Date.now()>end)return;go();setTimeout(hold,80)};hold()}}catch{}
// Hero video: small file on phones, none when the visitor asked for less data or motion
const v=$(".hero video");if(v){const b=$(".vbtn"),slow=navigator.connection&&navigator.connection.saveData;const load=()=>{if(!v.src)v.src=innerWidth<800?v.dataset.sm:v.dataset.lg};
const sync=()=>{b.classList.toggle("off",v.paused);b.setAttribute("aria-label",T[v.paused?2:3])};let held=calm||slow;b.hidden=false;sync();v.onplay=v.onpause=sync;b.onclick=()=>{load();if(v.paused){held=false;v.play()}else{held=true;v.pause()}};
if(!held){load();v.play().catch(()=>{})}new IntersectionObserver(([x])=>{if(held||!v.src)return;x.isIntersecting?v.play().catch(()=>{}):v.pause()}).observe(v)}
// Light lab: scroll picks the sheet
const lab=$(".lab");if(lab){const st=$(".stage"),steps=$$(".step"),L=[["0px",0,1],["5px",4,1],["11px",8,1.05],["19px",46,1.35],["38px",93,1.3],["0px",0,1],["0px",0,1]];let cur=-1;
const sh=$(".sheet"),inn=$(".leds.in"),fit=()=>{inn.style.cssText=`inset:auto;left:${-sh.offsetLeft}px;top:${-sh.offsetTop}px;width:${st.clientWidth}px;height:${st.clientHeight}px`};fit();addEventListener("resize",fit);
const run=()=>{const r=lab.getBoundingClientRect(),i=Math.max(0,Math.min(6,Math.floor(-r.top/(r.height-innerHeight)*7)));if(i===cur)return;cur=i;steps.forEach((s,k)=>s.classList.toggle("on",k===i));st.dataset.i=i;st.href=$("a",steps[i]).getAttribute("href");["--b","--v","--l"].forEach((p,k)=>st.style.setProperty(p,L[i][k]))};addEventListener("scroll",run,{passive:true});addEventListener("resize",run);run()}
// Statement words
const w=$(".words");if(w&&!calm){const t=w.textContent.split(" ");w.innerHTML=t.map(x=>`<span>${x}</span>`).join(" ");const sp=$$("span",w),f=()=>{const r=w.getBoundingClientRect(),p=(innerHeight*.88-r.top)/(innerHeight*.55);sp.forEach((s,i)=>s.classList.toggle("on",i/sp.length<p))};addEventListener("scroll",f,{passive:true});f()}
// Orbit
const ring=$(".ring");if(ring){const im=$$("img",ring);let a=0,last=0,vis=false;const place=()=>{const W=ring.clientWidth,H=ring.clientHeight,rx=W<700?W*.55:W*.39,ry=H*.36;im.forEach((m,i)=>{const t=a+i/im.length*6.2832,d=(Math.sin(t)+1)/2;m.style.transform=`translate(${Math.cos(t)*rx}px,${Math.sin(t)*ry}px) scale(${.55+d*.5})`})};
const tick=n=>{if(!vis)return;a+=Math.min(50,n-last)*.00011;last=n;place();requestAnimationFrame(tick)};place();addEventListener("resize",place);
if(!calm){new IntersectionObserver(([x])=>{const was=vis;vis=x.isIntersecting;if(vis&&!was){last=performance.now();requestAnimationFrame(tick)}}).observe(ring);const s=$(".swap"),k=$$("i",s);let i=0;s.classList.add("run");k[0].classList.add("on");setInterval(()=>{k[i].classList.remove("on");i=(i+1)%k.length;k[i].classList.add("on")},2400)}}
// Sheet thickness slider
const th=$("#thk");if(th){const sv=$(".slab svg"),gl=$("#gl"),draw=t=>{const h=6+t*6,P=a=>a.map(p=>p.join()).join(" ");$(".f1").setAttribute("points",P([[30,115],[360,210],[360,210+h],[30,115+h]]));$(".f2").setAttribute("points",P([[360,210],[540,115],[540,115+h],[360,210+h]]));[["d1",175,186],["d2",478,192]].forEach(([c,x,y])=>{const e=$("."+c);e.setAttribute("x",x);e.setAttribute("y",y+h+8)})},
set=()=>{const t=+th.value;draw(t);$(".slab output").textContent=t+" mm";$("#slabkg").textContent=(1.2*2.44*1.19*t).toFixed(1)+" kg"};let touched=false;th.oninput=()=>{touched=true;set()};set();
sv.onpointermove=e=>{const r=sv.getBoundingClientRect();gl.setAttribute("gradientTransform",`translate(${(e.clientX-r.left)/r.width*570+60} 0)`)};
if(!calm){const io=new IntersectionObserver(([x])=>{if(!x.isIntersecting)return;io.disconnect();const s=performance.now(),run=n=>{const p=Math.min(1,(n-s)/2200),q=1-(1-p)**3;gl.setAttribute("gradientTransform",`translate(${q*760} 0)`);if(!touched){const t=p<1?3+Math.sin(p*Math.PI)*9:3;draw(t);$(".slab output").textContent=Math.round(t)+" mm";$("#slabkg").textContent=(1.2*2.44*1.19*Math.round(t)).toFixed(1)+" kg";th.value=Math.round(t)}if(p<1)requestAnimationFrame(run)};requestAnimationFrame(run)},{threshold:.6});io.observe(sv)}}
// Footer year
$$(".yr").forEach(y=>y.textContent=Math.max(2027,new Date().getFullYear()));
// Copy email address
const cp=$(".copy"),cl=cp&&cp.textContent;if(cp)cp.onclick=()=>{const done=ok=>{cp.textContent=T[ok?0:1];setTimeout(()=>cp.textContent=cl,2200)};try{navigator.clipboard.writeText(cp.dataset.copy).then(()=>done(true),()=>done(false))}catch{done(false)}};
// Weight calculator
const c=$("#calc");if(c){const n=x=>x.toLocaleString("en-AU",{maximumFractionDigits:x<100?1:0}),f=()=>{const g=k=>+c.elements[k].value||0,k=g("w")*g("l")*g("t")*g("d")/1e6;$("#r1").textContent=n(k)+" kg";$("#r2").textContent=n(k*g("q"))+" kg";$("#r3").textContent=k?Math.floor(1000/k).toLocaleString("en-AU"):"–"};c.oninput=f;c.onsubmit=e=>e.preventDefault();f()}
// Sample form: fills in the visitor's own email or WhatsApp
const q=$("#quote");if(q){const u=new URLSearchParams(location.search);[["product","Product"]].forEach(([p,n])=>{const s=q.elements[n],x=u.get(p);if(x&&[...s.options].some(o=>o.value===x))s.value=x});
q.onsubmit=e=>{e.preventDefault();const t=$$("select,input,textarea",q).filter(x=>x.value).map(x=>`${x.name}: ${x.tagName==="SELECT"?(x.selectedOptions[0].dataset.en||x.selectedOptions[0].text):x.value}`).join("\n"),wa=e.submitter&&e.submitter.value==="wa";
if(wa)window.open(`https://wa.me/${q.dataset.wa}?text=${encodeURIComponent(t)}`,"_blank","noopener");else location.href=`mailto:${q.dataset.mail}?subject=${encodeURIComponent("Sample request: "+q.elements.Company.value)}&body=${encodeURIComponent(t)}`}}
})();
