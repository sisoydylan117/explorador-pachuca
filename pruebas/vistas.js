// Capturas de todas las pantallas con avance de ejemplo. Uso: node pruebas/vistas.js carpeta
const {chromium}=require('playwright'),http=require('http'),fs=require('fs');const out=process.argv[2];
(async()=>{const app=__dirname+'/../',T={html:'text/html',css:'text/css',js:'text/javascript',json:'application/json',png:'image/png'};const srv=require('./servidor')(8130,t=>t.replace("go('mapa');\n(async","window.T=n=>{let s=3;const R=()=>(s=s*16807%2147483647)/2147483647;for(let i=0;i<n;i++){const o=i%5<2?M.x[i%12].o:i%5===2?M.l[i%12].o:[pos[0]+(R()-.5)*1600,pos[1]+(R()-.5)*1600];goTo(...o);for(const q of path||[]){const [a,b]=pos,k=Math.max(1,Math.ceil(Math.hypot(q[0]-a,q[1]-b)/25));for(let j=1;j<=k;j++)step(a+(q[0]-a)*j/k,b+(q[1]-b)*j/k)}path=null}cards.length=0;cur=null;$('card').hidden=true;hud()};\ngo('mapa');\n(async"));
const px=process.env.HTTPS_PROXY,b=await chromium.launch(px?{proxy:{server:px,bypass:'localhost'}}:{});const c=await b.newContext({viewport:{width:384,height:800},isMobile:true,hasTouch:true,geolocation:{longitude:-98.7302,latitude:20.1262,accuracy:7},permissions:['geolocation']});
const p=await c.newPage();p.on('pageerror',e=>console.log('ERROR',e.message));p.on('console',m=>m.type()==='error'&&console.log('CONSOLA',m.text()));
let n=0;const shot=async(ms=600)=>{await p.waitForTimeout(ms);await p.screenshot({path:`${out}/v${String(++n).padStart(2,0)}.png`})};
await p.goto('http://localhost:8130/');await p.waitForSelector('#hSim',{timeout:20000});await shot(2600);
await p.click('#hSim');await p.waitForTimeout(700);await p.evaluate(()=>document.fonts.ready);await shot();
while(await p.isVisible('#cc'))await p.click('#cc');
await p.evaluate(()=>T(40));await p.click('#bGo');await shot(1500);await p.mouse.move(190,300);await p.mouse.wheel(0,620);await shot(400);
const ov=async v=>{const w=await p.evaluate(()=>[...document.querySelectorAll('.view:not([hidden])')].map(e=>e.scrollWidth-e.clientWidth));if(w.some(x=>x>0))console.log(v,'desborde',w)};
for(const v of ['colonias','lugares','insignias','perfil']){await p.click(`[data-v=${v}]`);await shot();await ov(v);await p.evaluate(v=>document.getElementById('v-'+v).scrollTop=640,v);await shot(300)}
await p.click('#bFaq');await p.click('#faq summary');await shot();await ov('ayuda');
await p.click('[data-v=insignias]');await p.click('#secs button:not([disabled])');await shot();await p.click('#dMedal [data-x]');
await p.click('[data-v=mapa]');await p.click('#bSet');await shot(400);await p.click('#dSet [data-x]');
await p.click('#bGps');await p.waitForTimeout(1500);await shot(900);while(await p.isVisible('#cc'))await p.click('#cc');
for(let i=1;i<=6;i++){await c.setGeolocation({longitude:-98.7302-i*.0003,latitude:20.1262-i*.0002,accuracy:7});await p.waitForTimeout(600)}while(await p.isVisible('#cc'))await p.click('#cc');await shot(1200);
await p.click('#bGps');await shot();await p.click('#dSum [data-x]');await shot(300);
await b.close();srv.close()})().catch(e=>{console.log('FALLO',e.message);process.exit(1)});
