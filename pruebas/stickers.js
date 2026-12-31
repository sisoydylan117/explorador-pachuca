// Insignias secretas, stickers transparentes y zoom bloqueado en menús
const {chromium}=require('playwright'),http=require('http'),fs=require('fs');const out=process.argv[2];
(async()=>{const app=__dirname+'/../';const srv=http.createServer((q,r)=>{const f=q.url==='/'?'index.html':q.url.slice(1);if(!fs.existsSync(app+f)){r.writeHead(404);return r.end()}r.setHeader('content-type',f.endsWith('html')?'text/html':'application/json');fs.createReadStream(app+f).pipe(r)}).listen(8126);
const b=await chromium.launch(),c=await b.newContext({viewport:{width:384,height:780},hasTouch:true,isMobile:true});await c.route(/googleapis/,r=>r.abort());
const X=JSON.parse(fs.readFileSync(app+'mapa.json')).filter(o=>o.t==='x');
await c.addInitScript(n=>{if(!localStorage.getItem('explorador-sim')){const s={};for(let i=0;i<n;i++)s[i]=1.79e12;localStorage.setItem('explorador-sim',JSON.stringify({v:2,secrets:s,medals:{p1:1.79e12},trail:[-0,0,200],pos:[0,0]}))}},X.length-2);
const p=await c.newPage();p.on('pageerror',e=>console.log('ERROR',e.message));await p.goto('http://localhost:8126/');await p.waitForSelector('#load',{state:'hidden'});
const cdp=await c.newCDPSession(p),scale=()=>p.evaluate(()=>visualViewport.scale);
const pinch=()=>cdp.send('Input.synthesizePinchGesture',{x:190,y:380,scaleFactor:2.5,relativeSpeed:900});
const shot=()=>p.screenshot();const m0=await shot();await pinch();await p.waitForTimeout(200);console.log('mapa: página',await scale(),'mapa cambió',!m0.equals(await shot()));
for(const v of ['colonias','insignias','perfil']){await p.click(`[data-v=${v}]`);await pinch();console.log(v,'escala',await scale())}
await p.click('[data-v=insignias]');await p.evaluate(()=>document.getElementById('v-insignias').scrollTop=0);await p.screenshot({path:out+'/s1.png'});
const alpha=()=>p.evaluate(async()=>{const i=document.getElementById('si');await i.decode();const k=document.createElement('canvas');k.width=k.height=1080;const x=k.getContext('2d');x.drawImage(i,0,0);const a=(u,v)=>x.getImageData(u,v,1,1).data[3];return ['esquinas',a(2,2),a(1077,2),a(2,1077),a(1077,1077),'centro',a(540,540),'borde sup/der',a(540,0),a(1079,540)]});
await p.click('#secs button');await p.waitForTimeout(200);await p.screenshot({path:out+'/s2.png'});await p.click('#hs');await p.waitForTimeout(300);console.log(await alpha());await p.screenshot({path:out+'/s3.png'});await p.click('#dShare [data-x]');
await p.click('#medals button:not([disabled])');await p.click('#hs');await p.waitForTimeout(300);console.log(await alpha());await p.screenshot({path:out+'/s4.png'});
const [d]=await Promise.all([p.waitForEvent('download',{timeout:5000}),p.click('#bSave')]);console.log('descarga',d.suggestedFilename(),fs.statSync(await d.path()).size,'bytes');
await b.close();srv.close()})().catch(e=>{console.log('FALLO',e.message);process.exit(1)});
