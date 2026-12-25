// © 2026 Rubén Tinedo · TinergIA · edita-hablando. Gratis para usar; prohibido venderla, revenderla o redistribuirla. Ver LICENCIA.md
// edita-hablando · mascota. Un robot dibujado cuadro a cuadro (diseño propio). mascota({desde:'claude',saltos:['mira','aquí'],hasta:'sígueme'})
// ¿Quieres la tuya? Cambia MAS (12 columnas × 12 filas) y PA (los colores de cada letra).
const MAS=['.....aa.....','.....dd.....','..cccccccc..','.cCccccccce.','.cnnnnnnnne.','.cnwnnnnwne.','.cnwnnnnwne.','.cnnnnnnnne.','.cccccccee..','..cccccee...','..cc....ee..','..nn....nn..'];
const PA={a:'#FFD23E',d:'#8CA9B8',c:'#22D3EE',C:'#CFFAFF',e:'#0891B2',n:'#072B47',w:'#EAFDFF'};
const BCX=$('#bicho').getContext('2d'); const BICHOS=[];
// (x,y) = suelo entre los pies · k = tamaño de un cuadro
function dibujaMascota(c,x,y,k,{sx=1,sy=1,rot=0,cierra=false,habla=false,al=1,suelo=y,sombra=true}={}){if(al<=0)return;const n=MAS[0].length,m=MAS.length;
 if(sombra){const h=C((suelo-y)/420);c.save();c.globalAlpha=al*.4*(1-h);c.fillStyle='#04121c';c.beginPath();c.ellipse(x,suelo+4,k*(5.4-2*h),k*.9,0,0,7);c.fill();c.restore()}
 c.save();c.globalAlpha=al;c.translate(x,y);c.translate(0,-k*m/2);c.rotate(rot);c.translate(0,k*m/2);c.scale(sx,sy);const pinta=(f,g,col)=>MAS.forEach((r,j)=>[...r].forEach((h,i)=>{if(!PA[h])return;const q=col||PA[(cierra&&h==='w'&&j===5)?'n':h];c.fillStyle=q;c.fillRect((i-n/2)*k-f,(j-m)*k-f,k+g,k+g)}));
 pinta(5,10,'#071A29');pinta(0,.6);if(habla){c.fillStyle=PA.w;c.fillRect(-1.5*k,(7-m)*k+k*.1,3*k,k*.6)}c.restore()}
// un camino de saltos: K=[{t,x,y}] · t = momento en que cae
function saltaMascota(K,t,D=.38){if(t<K[0].t-D)return null;let i=K.length-1;while(i>=0&&t<K[i].t)i--;const a=K[i],b=K[i+1],o=a||{x:K[0].x<540?-160:1240,y:K[0].y},r={x:o.x,y:o.y,suelo:o.y};
 if(b&&t>=b.t-D){const u=C((t-b.t+D)/D),cruza=(o.x-540)*(b.x-540)<0&&a,h=cruza?-150:170;r.x=L(o.x,b.x,u);r.suelo=L(o.y,b.y,u)+(cruza?300:0);r.y=L(o.y,b.y,u)-4*h*u*(1-u); // si cambia de lado pasa por debajo, nunca por delante de la cara
  const v=Math.abs(1-2*u);r.sy=1+.2*v;r.sx=1-.13*v;r.rot=Math.sin(u*Math.PI)*(b.x-o.x)/1400;return r}
 if(b&&b.t-D-t<.1){const q=1-(b.t-D-t)/.1;r.sy=1-.18*q;r.sx=1+.11*q;return r}
 const q=t-a.t,e=Math.exp(-q*9);r.sy=(1-.22*e*Math.cos(q*26))*(1+.02*Math.sin(t*7));r.sx=1+.13*e*Math.cos(q*26);r.cierra=((t*.9+.3)%1.7)<.1;return r}
// MASCOTA · entra saltando desde un lado, salta en cada palabra que digas y se va. sitio: 'suelo' (al lado de tu hombro) o [[x,y],…]
function mascota({desde,saltos=[],hasta,sitios=[[846,1236],[190,1236]],tam=15}={}){const a=cuando(desde)+.05,b=cuando(hasta,DUR),ts=[a,...saltos.map(x=>cuando(x)+.05)],K=ts.map((t,i)=>({t:t+.3,x:sitios[i%sitios.length][0],y:sitios[i%sitios.length][1]}));K.forEach(k=>{sonido(k.t-.36,'swoosh',.45);sonido(k.t,'pop',.7);momento(k.t)});momento(b);
 BICHOS.push({a:a-.1,b,f(t){const p=saltaMascota(K,t);if(!p)return;const o=sale(P(t,b-.28,.26));dibujaMascota(BCX,p.x,p.y+o*700,tam,p)}})}
pieza(t=>{BCX.clearRect(0,0,1080,1920);BICHOS.forEach(x=>{if(t>=x.a&&t<x.b)x.f(t)})})
