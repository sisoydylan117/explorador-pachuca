// Mural según avance y apartado de lugares. Uso: node pruebas/mural.js carpeta
const {chromium}=require('playwright'),O=process.argv[2]||'.';const srv=require('./servidor')(8134,t=>t.replace("go('mapa');\n(async","window.T={tuza:()=>{const o=M.x.find(o=>o.a==='tuza').o;pos=[...o];mark(...o)}};go('mapa');\n(async"));
(async()=>{const px=process.env.HTTPS_PROXY,b=await chromium.launch(px?{proxy:{server:px,bypass:'localhost'}}:{}),c=await b.newContext({viewport:{width:360,height:760},isMobile:true,hasTouch:true,deviceScaleFactor:2}),p=await c.newPage();p.on('pageerror',e=>{console.log('ERROR',e.message);process.exitCode=1});
const ok=(n,v)=>{console.log(v?'bien':'FALLA',n);if(!v)process.exitCode=1},W=t=>p.waitForTimeout(t),foto=n=>p.screenshot({path:`${O}/k${n}.png`});
await p.goto('http://localhost:8134/');await p.waitForSelector('#hSim');await W(2600);await foto(0);ok('portada completa',await p.evaluate(()=>!document.querySelectorAll('#escena .falta').length));
await p.click('#hSim');await W(700);while(await p.isVisible('#cc'))await p.click('#cc');
await p.click('[data-v=colonias]');await W(2200);const m=await p.evaluate(()=>[document.querySelectorAll('#escenaMia .falta').length,document.querySelectorAll('#escenaMia .pinta').length,document.getElementById('tp').textContent]);console.log(m);ok('reloj a color, lo demás no',m[0]===12);ok('pocas casas',m[1]>0&&m[1]<5);await foto(1);
ok('7 siluetas negras',await p.evaluate(()=>{const n=[...document.querySelectorAll('#escenaMia .falta.secreta')];return n.length===7&&n.every(e=>getComputedStyle(e).filter==='brightness(0)')}));
// encontrar la tuza: se pinta sola al volver, con animación solo la primera vez
await p.click('[data-v=mapa]');await p.evaluate(()=>T.tuza());await W(300);while(await p.isVisible('#cc'))await p.click('#cc');const ve=()=>p.evaluate(()=>[document.querySelectorAll('#escenaMia .falta.secreta').length,document.querySelectorAll('#escenaMia .nueva.secreta').length]);
await p.click('[data-v=colonias]');const a1=await ve();await W(2500);await foto(7);ok('tuza a color en automático',a1[0]===6&&a1[1]===1&&await p.evaluate(()=>getComputedStyle(document.querySelector('#escenaMia .nueva.secreta')).filter).then(f=>['none','brightness(1) saturate(1)'].includes(f)));
await p.click('[data-v=mapa]');await p.click('[data-v=colonias]');ok('la animación no se repite',(await ve()).join()==='6,0');
const niveles=await p.evaluate(()=>[0,.07,.25,.5,1].map(q=>{const d=document.createElement('div');d.innerHTML=ARTE.portada({p:q,ok:()=>q>.4});return d.querySelectorAll('.pinta').length}));console.log('casas por nivel',niveles);ok('crece con el avance',niveles[0]===0&&niveles.every((v,i)=>!i||v>niveles[i-1]));
await p.evaluate(()=>{const e=document.getElementById('escenaMia');e.innerHTML=ARTE.portada({p:.5,ok:k=>['reloj','estadio','casco','balon','tuza','plata'].includes(k)});document.getElementById('v-colonias').scrollTop=150});await W(2200);await foto(2);
await p.evaluate(()=>{document.getElementById('v-colonias').scrollTop=0});await p.click('#tc');await W(300);ok('casitas',await p.isVisible('#mural'));
await p.click('[data-v=lugares]');await W(500);ok('12 lugares y los cerros',await p.evaluate(()=>document.querySelectorAll('#pl button').length===12&&document.querySelectorAll('#cimas button').length>20));ok('sin desborde',await p.evaluate(()=>{const e=document.getElementById('v-lugares');return e.scrollWidth<=e.clientWidth}));await foto(3);
await p.evaluate(()=>document.getElementById('cimas').scrollIntoView());await W(300);await foto(4);
await p.click('#pl .no >> nth=0');await W(600);ok('lugar por descubrir con ruta',(await p.innerText('#card')).includes('Te falta conocerlo')&&(await p.getAttribute('.maps','href')).includes('destination'));await foto(5);await p.click('#cc');
await p.click('[data-v=lugares]');await p.click('#pl .si >> nth=0');await W(400);ok('lugar visitado',(await p.innerText('#card')).includes('Reloj'));await p.click('#cc');
await p.click('[data-v=lugares]');await p.click('#cimas button >> nth=0');await W(400);ok('cerro',(await p.innerText('#card')).includes('Te falta'));
await p.setViewportSize({width:1100,height:800});await p.click('[data-v=colonias]');await W(2000);await foto(6);
await b.close();srv.close()})().catch(e=>{console.log(e.message);process.exit(1)})
