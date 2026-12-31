const {chromium}=require('playwright'),http=require('http'),fs=require('fs');const out=process.argv[2];
(async()=>{
const app=__dirname+'/../';const srv=http.createServer((q,r)=>{const f=q.url==='/'?'index.html':q.url.slice(1);if(!fs.existsSync(app+f)){r.writeHead(404);return r.end()}r.setHeader('content-type',f.endsWith('html')?'text/html':'application/json');fs.createReadStream(app+f).pipe(r)}).listen(8123);
const b=await chromium.launch();const c=await b.newContext({viewport:{width:384,height:780},hasTouch:true,geolocation:{longitude:-98.7302,latitude:20.1267,accuracy:8},permissions:['geolocation']});
await c.route(/googleapis/,r=>r.abort());const p=await c.newPage();p.on('pageerror',e=>console.log('ERROR',e.message));p.on('console',m=>m.type()==='error'&&!/ERR_FAILED|404/.test(m.text())&&console.log('CONSOLA',m.text()));
let t=Date.now();await p.goto('http://localhost:8123/');await p.waitForSelector('#load',{state:'hidden'});console.log('carga ms',Date.now()-t);
await p.waitForTimeout(400);await p.screenshot({path:out+'/1.png'});
const st=k=>p.evaluate(k=>JSON.parse(localStorage.getItem('explorador-'+k)),k);
await p.click('#cc');await p.click('#bSpd');await p.click('#bGo');
for(let i=0;i<25;i++){await p.waitForTimeout(700);if(await p.isVisible('#cc'))await p.click('#cc').catch(()=>{})}
await p.screenshot({path:out+'/2.png'});await p.waitForTimeout(3200);let s=await st('sim');console.log('sim',s.km,Object.keys(s.medals),Object.keys(s.places),Object.keys(s.secrets),s.trail.length/3);
await p.click('[data-v=colonias]');await p.waitForTimeout(100);await p.screenshot({path:out+'/3.png'});
await p.click('[data-v=insignias]');await p.waitForTimeout(100);await p.screenshot({path:out+'/4.png'});await p.click('#medals button:not([disabled])');await p.click('#hs');await p.waitForTimeout(400);await p.screenshot({path:out+'/5.png'});await p.click('#dShare [data-x]');
await p.click('[data-v=perfil]');await p.fill('#name','Prueba');await p.screenshot({path:out+'/6.png'});
await p.click('[data-v=mapa]');if(await p.textContent('#bGo')==='Detener')await p.click('#bGo');
await p.click('#bNote');for(const m of ['eres un p3ndejo','llama 771 123 4567','¡Qué bonita vista!']){await p.fill('#nt',m);await p.click('#fNote .main');console.log(m,'->',await p.isVisible('#dNote')?await p.textContent('#ne'):'publicado')}
while(await p.isVisible('#cc'))await p.click('#cc');
// recarga conserva avance
await p.evaluate(()=>dispatchEvent(new Event('pagehide')));const a=await st('sim');await p.reload();await p.waitForSelector('#load',{state:'hidden'});const d=await st('sim');console.log('conserva',d.trail.length>=a.trail.length&&d.prof.n==='Prueba');
// GPS simulado por el navegador: 10 lecturas y un salto imposible
await p.click('#bGps');await p.waitForTimeout(600);for(let i=1;i<=10;i++){await c.setGeolocation({longitude:-98.7302+i*.0002,latitude:20.1267,accuracy:8});await p.waitForTimeout(1000)}
await c.setGeolocation({longitude:-98.77,latitude:20.09,accuracy:8});await p.waitForTimeout(3500);s=await st('gps');console.log('gps (≈209 m)',s.km,Object.keys(s.places));await p.screenshot({path:out+'/7.png'});
await b.close();srv.close()})().catch(e=>{console.log('FALLO',e.message);process.exit(1)});
