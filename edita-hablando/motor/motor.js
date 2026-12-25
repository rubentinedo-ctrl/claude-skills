// © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
// edita-hablando · motor. Pinta el reel para cualquier instante t con pinta(t). Todo se ancla a palabras, nunca a segundos a mano.
const PAL=window.PALABRAS, W=PAL.palabras, DUR=PAL.dur, FPS=PAL.fps, CAB=PAL.cabeza||490; // CAB: altura de la coronilla en la cámara de cerca
const $=s=>document.querySelector(s);
const nz=s=>String(s).toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g,'');
// ── curvas ──
const C=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), P=(t,a,d)=>C((t-a)/d), L=(a,b,u)=>a+(b-a)*u;
const suave=u=>1-Math.pow(1-u,4), vaiven=u=>u<.5?8*u**4:1-Math.pow(-2*u+2,4)/2, sale=u=>u*u*u, rebote=u=>{const c=1.9;return 1+(c+1)*Math.pow(u-1,3)+c*Math.pow(u-1,2)};
const azar=n=>{const x=Math.sin(n*127.1+3.7)*43758.5453;return x-Math.floor(x)}, mod=(a,b)=>((a%b)+b)%b;
// ── dibujo ──
const crea=(capa,html)=>{const d=document.createElement('div');d.innerHTML=html.trim();const e=d.firstChild;$(capa).appendChild(e);return e};
const S=(e,o)=>{for(const k in o)e.style[k]=o[k]}, ver=(e,o)=>{e.style.opacity=o;e.style.visibility=o<=.002?'hidden':'visible'};
const esc=s=>String(s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]));
const letras=s=>[...s].map(c=>`<span>${c===' '?'&nbsp;':esc(c)}</span>`).join('');
const regla=document.createElement('canvas').getContext('2d');
const talla=(txt,max=300,ancho=920)=>{regla.font='900 100px T';return Math.round(Math.min(max,ancho/(regla.measureText(txt).width*.98)*100))}; // el tamaño más grande que cabe
const LEJOS=560, ABI=(PAL.encuadre||{}).abierto, cabEn=t=>({lejos:LEJOS,abierto:ABI&&ABI[3]})[CAM[camEn(t)][1]]||CAB; // dónde está la coronilla según la cámara
const altura=(tam,t=0)=>Math.max(236,Math.round(cabEn(t)+L(8,66,C((tam-185)/85))-.86*tam)); // la cabeza siempre tapa un poco la palabra: más si es corta, lo justo para que se lea si es larga, para que se lean
const cabe=(txt,max,t=0)=>talla(txt,max,Math.min(920,1000/(CAM[camEn(t)][3]||1))); // el tamaño que cabe contando el zoom de la cámara
function entra(e,t,a,b,{d=.5,y=60,bl=26,sc=.9,x=0,rot=0,din=.25}={}){const u=suave(P(t,a,d)),v=sale(P(t,b-din,din));ver(e,t<a||t>=b?0:u*(1-v));S(e,{transform:`translate(${x*(1-u)}px,${y*(1-u)-40*v}px) scale(${L(sc,1,u)}) rotate(${rot}deg)`,filter:`blur(${(1-u)*bl+v*16}px)`})}

// ── anclas ── 'fondo' = cuando empieza a decir «fondo» · 'fondo>' = cuando termina · 'que#2' = la segunda vez · 'otro lugar' = una frase · también valen números
function busca(txt,n=1){const q=txt.split(/\s+/).map(nz).filter(Boolean);let c=0;for(let i=0;i<W.length;i++)if(q.length&&q.every((p,k)=>W[i+k]&&nz(W[i+k].p)===p)&&++c===n)return[i,i+q.length-1];throw new Error(`ancla perdida: «${txt}»${n>1?' (vez '+n+')':''}. Lo que se oye es: ${W.map(w=>w.p).join(' ')}`)}
const en=(txt,n)=>W[busca(txt,n)[0]].i, fin=(txt,n)=>W[busca(txt,n)[1]].f;
function cuando(x,def){if(x===undefined||x===null)return def;if(typeof x==='number')return x;let s=x.trim(),f=s.endsWith('>');if(f)s=s.slice(0,-1);const m=s.match(/^(.*)#(\d+)$/),n=m?+m[2]:1;if(m)s=m[1];return f?fin(s,n):en(s,n)}
const dichas=(a,b)=>W.filter(w=>w.i>=a-.01&&w.i<b);
const corte=x=>Math.round((x-.07)*FPS)/FPS-1e-4; // los cortes caen justo entre dos fotogramas

// ── piezas, momentos y sonidos ──
let BASE=0; const PIEZAS=[], MOM=[], SON=[], CALLA=[];
const pieza=f=>PIEZAS.push(f), momento=(...t)=>MOM.push(...t.filter(x=>x>=0&&x<=DUR));
const sonido=(t,tipo,fuerza=1)=>SON.push({t:Math.max(0,+cuando(t).toFixed(3)),tipo,fuerza});
const calla=(a,b)=>CALLA.push([cuando(a)-.01,cuando(b)-.01]); // sin subtítulos en este tramo
const colores=o=>{for(const k in o)document.documentElement.style.setProperty('--'+k,o[k])};
const color=k=>getComputedStyle(document.documentElement).getPropertyValue('--'+k).trim();

// primero(2.4) · los primeros fotogramas enseñan la cara de ese segundo (sonriendo, ojos abiertos): es lo que se ve en pausa y en la cuadrícula
let PRI=null; const primero=x=>{PRI=cuando(x)}, FIN=DUR+9;

// ── cámaras ── camaras([[0,'abierto'],['escribí','lejos'],['mira','cerca',1.1,1.15]]) · abierto = la toma casi entera, con tu mesa y tu habitación
let CAM=[[0,'cerca',1.02,1.07]];
function camaras(l){if(PIEZAS.length>BASE)throw new Error('camaras([...]) tiene que ir lo primero del reel');CAM=l.map(([x,tipo,z0,z1],i)=>{if(!['cerca','lejos','abierto'].includes(tipo))throw new Error('cámara desconocida: '+tipo+'. Hay: cerca, abierto, lejos');if(tipo==='abierto'&&!ABI)tipo='cerca';const a=i?corte(cuando(x)):0;return[a,tipo,z0??1,z1??(z0??1)+.05]});CAM.forEach((c,i)=>{if(i){if(c[0]<=CAM[i-1][0])throw new Error('las cámaras no están en orden (la número '+(i+1)+')');momento(c[0]);SON.push({t:Math.max(0,c[0]-.05),tipo:'whoosh',fuerza:.35})}})}
// en plano abierto se queda tu habitación: al cambiar de sitio la mesa se cortaría y parecería que flotas
const soloCerca=(a,b,que)=>CAM.forEach((c,i)=>{const f=CAM[i+1]?CAM[i+1][0]:DUR;if(c[1]==='abierto'&&Math.min(b,f)-Math.max(a,c[0])>.05)throw new Error(`«${que}» no puede ir en plano abierto (de ${c[0].toFixed(1)} a ${f.toFixed(1)} s): se vería la mesa cortada. Pon esa cámara en 'cerca'`)});
const camEn=t=>{let i=CAM.length-1;while(i&&t<CAM[i][0])i--;return i};

// ── subtítulos ── subtitulos({claves:['gratis','hoy'], y:1444})
let SUBOP={claves:[],y:1444,si:true}, SUBS=[]; const subtitulos=o=>{SUBOP={...SUBOP,...(o===false?{si:false}:o)}};
function montaSubs(){if(!SUBOP.si)return;const K=new Set(SUBOP.claves.map(nz));let g=[],n=0;const cierra=()=>{if(g.length){SUBS.push({w:g,a:g[0].i-.04,b:g[g.length-1].f+.16});g=[];n=0}};
 W.forEach(w=>{if(CALLA.some(c=>w.i>=c[0]&&w.i<c[1])){cierra();return}if(g.length&&(n+w.p.length>21||g.length>=4))cierra();g.push(w);n+=w.p.length+1;if(/[.?!,:;]$/.test(w.p))cierra()});cierra();
 SUBS.forEach((s,i)=>{if(SUBS[i+1])s.b=Math.min(s.b,SUBS[i+1].a);s.e=crea('#ui',`<div class="sub" style="top:${SUBOP.y}px">${s.w.map(w=>`<i class="${K.has(nz(w.p))?'k':''}">${esc(w.p.replace(/[.,:;]$/,''))}</i>`).join('')}</div>`);s.is=[...s.e.children];const an=s.e.scrollWidth;regla.font='600 62px C';const m=regla.measureText(s.w.map(w=>w.p).join('  ')).width;if(m>900)s.e.style.fontSize=Math.floor(62*900/m)+'px'})}
const pintaSubs=t=>SUBS.forEach(s=>{const on=t>=s.a&&t<s.b;s.e.style.visibility=on?'visible':'hidden';if(on)s.is.forEach((e,k)=>{const v=suave(P(t,s.w[k].i-.05,.24));S(e,{opacity:v,transform:`translateY(${(1-v)*22}px)`,filter:`blur(${(1-v)*12}px)`})})});

// ── un instante ──
let TIEMBLA=()=>0, LUZ=()=>({sala:.10,figura:'none'}); const SALTOS=PAL.saltos||[];
function escena(t){
 const i=camEn(t),a=CAM[i],b=CAM[i+1]?CAM[i+1][0]:DUR,cerca=a[1]!=='lejos',lug=typeof lugarEn==='function'?lugarEn(t):null;
 const n=SALTOS.filter(x=>x>a[0]+.05&&x<=t).length%2; // en cada corte de silencio, un pelín más cerca o más lejos: el salto no se nota
 let z=L(a[2],a[3],P(t,a[0],b-a[0]))+(cerca?n*.055:0)+(i?.05*Math.exp(-(t-a[0])*9):0); if(lug)z+=.03*Math.exp(-(t-lug.a)*5)*(t>=lug.a?1:0)+L(lug.zoom[0],lug.zoom[1],P(t,lug.a,lug.b-lug.a))-1;
 let x=Math.sin(t*.9)*3+Math.sin(t*2.1)*1.2,y=Math.cos(t*.7)*3;const m=TIEMBLA(t);if(m){x+=(azar(Math.floor(t*25))-.5)*m;y+=(azar(Math.floor(t*25)+50)-.5)*m}
 z=Math.max(z,1.0008+Math.max(Math.abs(x)/540,Math.abs(y)/844)); // la imagen siempre cubre el cuadro: sin rendijas en los bordes
 S($('#cam'),{transformOrigin:cerca?'50% 46%':'50% 44%',transform:`translate(${x}px,${y}px) scale(${z})`});
 $('#sala').style.display=$('#cerca').style.display=cerca?'block':'none';$('#lejos').style.display=$('#tarjeta').style.display=cerca?'none':'block';
 const l=LUZ(t,cerca);$('#sombra').style.opacity=cerca?l.sala:0;$('#cerca').style.filter=l.figura;$('#cerca').style.transform='none';
 $('#flash').style.opacity=i&&!lug?.16*Math.exp(-(t-a[0])*16):0;
 PIEZAS.forEach(f=>f(t));pintaSubs(t)}
// ── fotogramas de la toma ──
let ULT='';const pon=(e,f)=>{e.src=f;return e.decode().catch(()=>{throw new Error('falta '+f+': ejecuta «fotogramas»')})};
window.pinta=async(t,cara)=>{const tc=PRI!==null&&t<4/FPS?PRI:cara??t,q=C(Math.floor(tc*FPS+1e-6),0,PAL.fotogramas-1),ps=typeof pasoEn==='function'&&tc!==PRI?pasoEn(t):0,n=String(ps?q-q%ps:q).padStart(5,'0'),cam=CAM[camEn(t)][1],lug=typeof lugarEn==='function'?lugarEn(t):null,luz=lug&&cam==='cerca'?'-'+lug.luz+'-'+lug.img.split('/').pop().split('.')[0]:'',k=n+cam+luz;
 if(k!==ULT){ULT=k;const d='trabajo/f/'+n;await Promise.all(cam==='cerca'?[pon($('#sala'),d+'-a.jpg'),pon($('#cerca'),d+'-b'+luz+'.webp')]:cam==='abierto'?[pon($('#sala'),d+'-e.jpg'),pon($('#cerca'),d+'-e.webp')]:[pon($('#tarjeta'),d+'-c.webp')])}escena(t)};
// ── ¿algo te tapa la cara o se sale? ── revisa(t) devuelve una lista de avisos
window.revisa=t=>{const E=PAL.encuadre||{};if(!E.caras)return[];const ca=CAM[camEn(t)][1],[z,x,y]=ca==='lejos'?E.lejos:ca==='abierto'?ABI:[E.z,E.dx,E.dy],c=E.caras.caja[Math.min(E.caras.caja.length-1,Math.round(t/E.caras.paso))],k=$('#cara');S(k,{left:c[0]*z+x+'px',top:c[1]*z+y+'px',width:c[2]*z+'px',height:c[3]*z+'px'});const f=k.getBoundingClientRect(),sal=[],se=e=>{const o=getComputedStyle(e);return o.visibility==='visible'&&+o.opacity>.3},cruza=r=>Math.max(0,Math.min(r.right,f.right)-Math.max(r.left,f.left))*Math.max(0,Math.min(r.bottom,f.bottom)-Math.max(r.top,f.top))/(f.width*f.height),nom=e=>(e.textContent||'').trim().slice(0,28)||e.className.baseVal||e.className||e.tagName;
 const l=[...$('#delante').children,...$('#ui').children,...$('#papel').querySelectorAll('.peg')].flatMap(e=>e.tagName==='svg'?[...e.children]:e.classList.contains('sub')||e.classList.contains('fir')?[...e.children]:[e]).filter(se);
 l.forEach(e=>{const r=e.getBoundingClientRect(),q=cruza(r);if(q>.07)sal.push({t,que:nom(e),tipo:'cara',cuanto:+q.toFixed(2)});if($('#ui').contains(e)&&r.width>20&&(r.left<36||r.right>1044||r.top<200||r.bottom>1610))sal.push({t,que:nom(e),tipo:'borde'})});
 const X=Math.max(0,Math.floor(f.left)),Y=Math.max(0,Math.floor(f.top)),d=$('#bicho').getContext('2d').getImageData(X,Y,Math.max(1,Math.floor(f.width)),Math.max(1,Math.floor(f.height))).data;let n=0;for(let i=3;i<d.length;i+=64)n+=d[i]>128;if(n/(d.length/64)>.07)sal.push({t,que:'la mascota',tipo:'cara',cuanto:+(n/(d.length/64)).toFixed(2)});return sal};
// ── arranque ── reel(()=>{…}) recibe el plan del reel
let PLAN=null;const reel=f=>{PLAN=f};
function arranca(){window.listo=(async()=>{await Promise.all(['900 50px T','700 50px T','600 50px C','700 50px M'].map(f=>document.fonts.load(f)));if(!PLAN)throw new Error('reel.js no llama a reel(()=>{…})');BASE=PIEZAS.length;PLAN();LUG.forEach(l=>soloCerca(l.a,l.b,'lugar'));PASOS.forEach(p=>soloCerca(p.a,p.b,'portada'));montaSubs();await Promise.all([...document.images].filter(i=>i.getAttribute('src')&&i.id!=='lejos').map(i=>i.decode().catch(()=>{throw new Error('no se puede abrir la imagen '+i.getAttribute('src'))})));if(window.trasCargar)window.trasCargar();
 const lug=typeof LUG==='undefined'?[]:LUG;
 window.info={dur:DUR,primero:PRI,fps:FPS,momentos:[...new Set(MOM.map(x=>+x.toFixed(3)))].sort((a,b)=>a-b),sonidos:SON.sort((a,b)=>a.t-b.t),camaras:CAM.map((c,i)=>[c[0],CAM[i+1]?CAM[i+1][0]:DUR,c[1]]),lugares:lug.map(l=>({a:l.a,b:l.b,luz:l.luz,img:l.img})),subtitulos:SUBS.map(s=>[+s.a.toFixed(2),s.w.map(w=>w.p).join(' ')])}})()}
