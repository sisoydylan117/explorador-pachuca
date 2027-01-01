// Segunda versión: migración, relleno, privadas, Maps, insignia holográfica, estilos y ritmo por radio
const {chromium}=require('playwright'),http=require('http'),fs=require('fs');const out=process.argv[2];
(async()=>{const app=__dirname+'/../';const srv=require('./servidor')(8124);
const b=await chromium.launch();
async function run(rad,tag){const c=await b.newContext({viewport:{width:384,height:780},hasTouch:true});await c.route(/googleapis/,r=>r.abort());const p=await c.newPage();p.on('pageerror',e=>console.log('ERROR',e.message));
 await p.goto('http://localhost:8124/');await p.click('#hSim');await p.waitForSelector('#load',{state:'hidden'});
 const close=async()=>{while(await p.isVisible('#cc'))await p.click('#cc')};await close();
 await p.click('#bSet');await p.fill('#rad',String(rad));await p.click('#dSet [data-x]');await p.click('#bSpd');await p.click('#bGo');const fps=p.evaluate(()=>new Promise(r=>{let n=0,t=performance.now(),mx=0,l=t;const f=q=>{n++;mx=Math.max(mx,q-l);l=q;q-t<20000?requestAnimationFrame(f):r([Math.round(n/20),Math.round(mx)])};requestAnimationFrame(f)}));
 for(let i=0;i<28;i++){await p.waitForTimeout(1000);await close()}
 const f=await fps;await p.click('#bGo');await p.click('[data-v=perfil]');console.log(tag,'fps/peor ms',f,(await p.innerText('#nums')).replace(/\n+/g,' '));await p.click('[data-v=mapa]');await p.mouse.move(192,300);await p.mouse.wheel(0,500);await p.waitForTimeout(300);await p.screenshot({path:`${out}/r${rad}.png`});return p}
const [p]=await Promise.all([run(200,'200 m'),run(100,'100 m')]);
for(const [x,y] of [[100,330],[60,420],[300,420],[60,250],[300,250],[200,200],[120,300],[250,330]]){await p.touchscreen.tap(x,y);await p.waitForTimeout(250);if(await p.isVisible('#dMedal [data-x]')){await p.click('#dMedal [data-x]');continue}if(await p.isVisible('#ca'))break;if(await p.isVisible('#cc'))await p.click('#cc')}console.log(await p.innerText('#card'),await p.getAttribute('.maps','href'));await p.screenshot({path:out+'/m1.png'});
await p.click('#ca');await p.waitForTimeout(300);console.log('camina:',await p.innerText('#bGo'));await p.click('#bGo');
await p.click('[data-v=insignias]');await p.screenshot({path:out+'/m2.png'});await p.click('#medals button:not([disabled])');await p.waitForTimeout(200);await p.screenshot({path:out+'/m3.png'});await p.click('#hs');await p.waitForTimeout(400);await p.screenshot({path:out+'/m4.png'});await p.click('#dShare [data-x]');await p.click('[data-v=mapa]');
await p.click('#bSet');await p.selectOption('#city','puebla');await p.click('#dSet [data-x]');await p.waitForTimeout(200);await p.screenshot({path:out+'/m5.png'});
await p.evaluate(()=>{addEventListener('pagehide',()=>{const o=JSON.parse(localStorage.getItem('explorador-sim'));o.v=1;o.rad=100;delete o.city;localStorage.setItem('explorador-sim',JSON.stringify(o))})});await p.reload();await p.waitForSelector('#load',{state:'hidden'});await p.waitForTimeout(3400);console.log('migrado',await p.evaluate(()=>{const o=JSON.parse(localStorage.getItem('explorador-sim'));return [o.v,o.rad,o.city,o.trail.length/3]}));
await b.close();srv.close()})().catch(e=>{console.log('FALLO',e.message);process.exit(1)});
