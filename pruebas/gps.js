// Señal: normal, débil, aproximada, fuera del mapa y permiso negado
const {chromium}=require('playwright'),http=require('http'),fs=require('fs');const out=process.argv[2];
(async()=>{const app=__dirname+'/../';const srv=http.createServer((q,r)=>{const f=q.url==='/'?'index.html':q.url.slice(1);if(!fs.existsSync(app+f)){r.writeHead(404);return r.end()}r.setHeader('content-type',f.endsWith('html')?'text/html':'application/json');fs.createReadStream(app+f).pipe(r)}).listen(8127);
const b=await chromium.launch();const G=(accuracy,longitude=-98.7615,latitude=20.112)=>({longitude,latitude,accuracy});
const open=async(geo,perm=true)=>{const c=await b.newContext({viewport:{width:384,height:780},isMobile:true,hasTouch:true,geolocation:geo,permissions:perm?['geolocation']:[]});await c.route(/googleapis/,r=>r.abort());const p=await c.newPage();p.on('pageerror',e=>console.log('ERROR',e.message));await p.goto('http://localhost:8127/');await p.waitForSelector('#load',{state:'hidden'});await p.click('#bGps');await p.waitForTimeout(1500);return [c,p]};
const st=p=>p.evaluate(()=>[document.getElementById('gst').textContent,document.getElementById('zn').textContent]);
const trail=p=>p.evaluate(()=>{dispatchEvent(new Event('pagehide'));const o=JSON.parse(localStorage.getItem('explorador-gps'));return {puntos:o.trail.length/3,pie:Math.round(o.km.pie)}});
await Promise.all([
(async()=>{const [c,p]=await open(G(180));console.log('débil',await st(p),await trail(p));await p.screenshot({path:out+'/g1.png'});await c.setGeolocation(G(9));await p.waitForTimeout(1500);console.log('mejora',await st(p),await trail(p));for(let i=1;i<=4;i++){await c.setGeolocation(G(9,-98.7615+i*.0003));await p.waitForTimeout(1000)}console.log('camina ≈126 m',await trail(p));await p.screenshot({path:out+'/g2.png'})})(),
(async()=>{const [,p]=await open(G(2500));console.log('aproximada',await st(p),await trail(p))})(),
(async()=>{const [,p]=await open(G(10,-99.13,19.43));console.log('fuera',await st(p),await trail(p));await p.screenshot({path:out+'/g3.png'})})(),
(async()=>{const [,p]=await open(G(10),false);console.log('negado',await st(p));await p.screenshot({path:out+'/g4.png'});await p.click('#bGps');console.log('vuelve a simular',await p.isVisible('#gst'),await p.isVisible('#bGo'))})()]);
await b.close();srv.close()})().catch(e=>{console.log('FALLO',e.message);process.exit(1)});
