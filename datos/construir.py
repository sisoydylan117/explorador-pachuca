# Convierte los datos abiertos en mapa.json (coordenadas locales en metros)
import json,math,collections,os
import numpy as np
from scipy.ndimage import gaussian_filter
import shapely
from shapely.ops import voronoi_diagram,unary_union
from shapely.strtree import STRtree
LON0,LAT0=-98.74,20.095
KX=111320*math.cos(math.radians(LAT0));KY=110700
def P(lon,lat): return (round((lon-LON0)*KX),round((LAT0-lat)*KY))
L=lambda n:[json.loads(l) for l in open(n+'.json')]
tr=lambda g:shapely.transform(g,lambda a:[[ (p[0]-LON0)*KX,(LAT0-p[1])*KY] for p in a])
# ---------- Zona explorable: donde hay traza urbana continua (km de calle por km2) ----------
CALLE={'primary','secondary','tertiary','residential','living_street','unclassified','unknown'}
Q=50;AX,AY,NX,NY=-12400,-6300,418,330;DENS=8
den=np.zeros((NY,NX))
for s in L('segment'):
    if s['subtype']!='road' or s['class'] not in CALLE: continue
    g=tr(shapely.from_wkt(s['wkt']));n=max(1,int(g.length/10))
    q=shapely.get_coordinates(shapely.line_interpolate_point(g,np.linspace(0,g.length,n)))
    a=((q[:,0]-AX)/Q).astype(int);b=((q[:,1]-AY)/Q).astype(int);ok=(q[:,0]>=AX)&(q[:,1]>=AY)&(a<NX)&(b<NY)
    np.add.at(den,(b[ok],a[ok]),g.length/n)
m=gaussian_filter(den,4)/Q**2*1000>DENS
big=lambda g:max(g.geoms,key=lambda p:p.area) if hasattr(g,'geoms') else g
LIM=big(unary_union([shapely.box(AX+a*Q,AY+b*Q,AX+(a+1)*Q,AY+(b+1)*Q) for b,a in zip(*np.nonzero(m))]).buffer(350).buffer(-350))
LIM=shapely.Polygon(LIM.exterior)
# los cerros a menos de 1 km de la ciudad entran con un corredor
PK=[]
for l in L('land'):
    if l['class']=='peak' and l['elevation']:
        g=shapely.from_wkt(l['wkt']);p=P(g.x,g.y);pt=shapely.Point(p)
        if AX<p[0]<AX+NX*Q and AY<p[1]<AY+NY*Q and LIM.distance(pt)<1000: PK.append((l['name'],l['elevation'],p))
LIM=big(unary_union([LIM]+[x for n,e,p in PK for x in (shapely.Point(p).buffer(380),shapely.shortest_line(shapely.Point(p),LIM).buffer(280))]))
LIM=big(shapely.Polygon(big(LIM.buffer(300).buffer(-550).buffer(250)).exterior).simplify(12))
X0,Y0,X1,Y1=[int(v) for v in (LIM.bounds[0]-50,LIM.bounds[1]-50,LIM.bounds[2]+50,LIM.bounds[3]+50)]
box=shapely.box(X0,Y0,X1,Y1);ORILLA=LIM.buffer(60);shapely.prepare(ORILLA);shapely.prepare(LIM)
out=[{'t':'meta','lon0':LON0,'lat0':LAT0,'kx':KX,'ky':KY,'b':[X0,Y0,X1,Y1],'lim':[int(round(v)) for c in LIM.exterior.coords for v in c]}]
CL={'trunk':0,'primary':0,'secondary':1,'tertiary':1,'residential':2,'living_street':2,'unclassified':2,'unknown':2,'service':3,'pedestrian':3,'footway':3,'steps':3,'path':3,'track':3,'cycleway':3}
S=[]
for s in L('segment'):
    if s['subtype']!='road' or s['class'] not in CL: continue
    priv=0
    for a in s['access_restrictions'] or []:
        w=a['when'] or {}
        if w.get('recognized')==['as_private'] or (a['access_type']=='denied' and (not a['when'] or (w.get('mode') and 'foot' in w['mode'] and not w.get('heading')))): priv=1
    pts=[P(*c) for c in shapely.from_wkt(s['wkt']).coords]
    pts=[p for i,p in enumerate(pts) if i==0 or p!=pts[i-1]]
    if len(pts)<2 or not ORILLA.contains(shapely.LineString(pts)): continue
    S.append((CL[s['class']],priv,pts,s['class']))
use=collections.Counter(p for _,_,pts,_ in S for p in set(pts))
for c,pr,pts,k in S:
    keep=[0]+[i for i in range(1,len(pts)-1) if use[pts[i]]>1]+[len(pts)-1]
    r=[]
    for a,b in zip(keep,keep[1:]):
        q=list(shapely.LineString(pts[a:b+1]).simplify(2).coords); r+=q[:-1]
    r.append(pts[-1]); f=[];px=py=0
    for x,y in r: x,y=int(x),int(y); f+=[x-px,y-py];px,py=x,y
    out.append({'t':'s','c':c,'w':int(k in('pedestrian','footway','steps','path')),'p':pr,'x':f})
flat=lambda ring:[int(round(v)) for c in ring for v in c]
def polys(g):
    return [p for p in (g.geoms if hasattr(g,'geoms') else [g]) if p.geom_type=='Polygon' and p.area>0]
for u in L('land_use'):
    if u['class'] in('park','nature_reserve','recreation_ground','plaza') and 'POLYGON' in u['wkt'] and 'Biósfera' not in (u['name'] or ''):
        g=tr(shapely.from_wkt(u['wkt'])).simplify(2)
        if g.is_valid and LIM.contains(g) and g.area>300:
            for p in polys(g): out.append({'t':'p','x':flat(p.exterior.coords)})
# colonias: puntos -> zonas aproximadas (Voronoi, máx. 900 m)
streets=unary_union([shapely.LineString(p) for c,pr,p,k in S if not pr and c<3])
tree=STRtree(list(streets.geoms))
SKIP={'Pachuca','Pachuca de Soto','Mineral de la Reforma','Plaza del Libro Trillas','Plaza Gral. Pedro María Anaya','Plaza Principal','Privada Rio Nazas','Aniceto Ortega','C. de las Animas'}
FIX={'GORRIONES':'Gorriones','Los Cripreses':'Los Cipreses','Camelia (Barrio la Camelia)':'La Camelia','El Bordo (Barrio del Bordo)':'El Bordo','Nva. Francisco I. Madero':'Nueva Francisco I. Madero','Amp. Santa Julia 3ra sección':'Santa Julia 3.ª sección','2da. sección Lomas Residencial Pachuca':'Lomas Residencial, 2.ª sección'}
Z=[];seen=set()
def add(n,p):
    if n in SKIP or n in seen or not LIM.contains(shapely.Point(p)) or any(math.dist(p,z[1])<SEP for z in Z): return
    seen.add(n);Z.append((FIX.get(n,n),p))
SEP=140
for d in L('division'):
    if d['subtype']!='county': g=shapely.from_wkt(d['wkt']);add(d['name'],P(g.x,g.y))
SEP=260
import re
NO=re.compile('habitaci|^casa|^C\\.H\\.|privada|^CFE$|CEUNI|condominio|torre|depart|asta bandera|^\\W*$',re.I)
MAYUS=lambda n:n if n!=n.upper() or len(n)<5 else n.title().replace(' De ',' de ').replace(' La ',' la ').replace(' El ',' el ').replace(' Del ',' del ')
nom={plain for plain in (z[0].lower() for z in Z)}
for u in sorted((u for u in L('land_use') if u['class']=='residential' and u['name'] and 'POLYGON' in u['wkt']),key=lambda u:-shapely.from_wkt(u['wkt']).area):
    n=u['name'].strip()
    if NO.search(n) or n.lower() in nom: continue
    c=tr(shapely.from_wkt(u['wkt']));q=c.representative_point() if not c.contains(c.centroid) else c.centroid;k=len(Z)
    if c.area<30000: continue
    lim=(MAYUS(n).replace('Amp. ','Ampliación ').replace('Fracc. ','').replace('Fraccionamiento ','').replace('Fracionamiento ','').replace('Haciandas','Haciendas').replace('Jarvier','Javier').replace('Bienestas','Bienestar').replace('°. Sección','.ª sección').replace('°','.ª').replace('2da sección','2.ª sección').replace('1ra sección','1.ª sección').replace('3ra sección','3.ª sección').replace('6ta sección','6.ª sección'))
    if lim.lower() in nom: continue
    FIX.setdefault(n,lim);nom.add(lim.lower());add(n,(round(q.x),round(q.y)))
    if len(Z)>k: nom.add(n.lower())
# se quitan las que casi no tienen calles, para que sus vecinas cubran ese espacio; así nada queda sin colonia
while 1:
    V=polys(voronoi_diagram(shapely.MultiPoint([z[1] for z in Z]),envelope=box));vt=STRtree(V)
    zones=[]
    for n,p in Z:
        pt=shapely.Point(p);v=next(V[i] for i in vt.query(pt) if V[i].covers(pt));g=v.intersection(LIM)
        zones.append((n,p,g,sum(shapely.intersection(tree.geometries[i],g).length for i in tree.query(g))))
    few=[z for z in zones if z[3]<1500]
    if not few: break
    few.sort(key=lambda z:z[3]);bad={z[1] for z in few[:max(1,len(few)//3)]};Z=[z for z in Z if z[1] not in bad]
# el orden de la versión anterior va primero: el avance guardado usa ese número
VIEJO=json.load(open('orden.json')) if os.path.exists('orden.json') else []
faltan=[n for n in VIEJO if n not in {z[0] for z in zones}];print('colonias que ya no están:',faltan)
pos={n:i for i,n in enumerate(VIEJO)};zones.sort(key=lambda z:pos.get(z[0],9999))
ahora={z[0]:i for i,z in enumerate(zones)};out[0]['v2']=[ahora.get(n,-1) for n in VIEJO]
cols=[]
for i,z in enumerate(zones):
    near=[cols[j] for j in range(i) if zones[j][2].distance(z[2])<5]
    cols.append(min(range(6),key=lambda k:(near.count(k),cols.count(k))))
for (n,p,g,ln),c in zip(zones,cols):
    out.append({'t':'z','n':n,'o':p,'c':c,'x':[flat(q.exterior.simplify(3).coords) for q in polys(g)]})
for n,e,p in PK:
    if LIM.contains(shapely.Point(p)): out.append({'t':'k','n':n,'e':e,'o':p})
F=[('reloj','Reloj Monumental',-98.73189,20.12728,'Se inauguró el 15 de septiembre de 1910 por el centenario de la Independencia. Mide 40 metros y sus cuatro esculturas de mármol representan la Libertad, la Independencia, la Constitución y la Reforma.'),
('cristo','Cristo Rey',-98.72227,20.12995,'Mide 33 metros y mira la ciudad desde el cerro de Santa Apolonia desde 1996. Se cuenta que lo prometieron unos mineros que quedaron atrapados y fueron rescatados.'),
('estadio','Estadio Hidalgo',-98.75619,20.10517,'Es la casa de los Tuzos. Fueron mineros ingleses quienes trajeron el futbol a Pachuca.'),
('mosaico','Homenaje a la Mujer del Mundo',-98.77337,20.09394,'Este mosaico para caminar encima es de Byron Gálvez. Mide unos 400 por 80 metros y tiene cerca de 7 millones de piezas en 45 colores.'),
('palmitas','Las Palmitas',-98.7427,20.11153,'El colectivo Germen Crew convirtió 209 casas del cerro en un solo mural de unos 20 mil metros cuadrados. Los colores de este mapa vienen de aquí.'),
('convento','Ex convento de San Francisco',-98.73156,20.12121,'Lo empezaron a construir a finales del siglo XVI. Hoy resguarda la Fototeca Nacional, con el famoso Archivo Casasola.'),
('rule','Casa Rule',-98.73024,20.12671,'Fue la mansión de Francis Rule, un empresario minero nacido en Cornualles, Inglaterra. Hoy es la sede del gobierno municipal.'),
('mineria','Museo de Minería',-98.7313,20.12541,'Guarda el archivo histórico de las minas de la comarca, la actividad que dio origen a la ciudad.'),
('juarez','Plaza Juárez',-98.73612,20.12291,'A un lado de la plaza está el Teatro Hidalgo Bartolomé de Medina. Lleva el nombre de quien desarrolló en Pachuca el beneficio de patio, un método para separar la plata con mercurio.'),
('rehilete','Museo El Rehilete',-98.77703,20.07665,'Es un museo interactivo pensado para niñas y niños. Junto a él hay un parque de dinosaurios.'),
('cubitos','Parque Ecológico Cubitos',-98.73957,20.0965,'Un cerro protegido en medio de la ciudad, con vegetación propia de zonas secas.'),
('parque','Parque Hidalgo',-98.73266,20.11929,'Uno de los parques más conocidos de la ciudad, a unos pasos del ex convento de San Francisco.'),
('gota','Auditorio Gota de Plata',-98.77448,20.09215,'Es obra de Migdal Arquitectos, de 2005. Su fachada plateada y negra recuerda la plata de Pachuca, y mira hacia el mosaico de Byron Gálvez.'),
('fama','Salón de la Fama del Futbol',-98.77361,20.09518,'Abrió en julio de 2011 dentro de un balón gigante de tres pisos. Junto a él está Mundo Futbol, un centro interactivo.'),
('biblioteca','Biblioteca Ricardo Garibay',-98.7746,20.09437,'Estrenó este edificio en mayo de 2007 y encabeza la red de bibliotecas públicas del estado. Lleva el nombre del escritor Ricardo Garibay, nacido en Tulancingo.'),
('metodista','Templo Metodista',-98.73134,20.12947,'Se inauguró en 1901, sobre todo para los mineros de Cornualles y sus familias. Francis Rule, el de la Casa Rule, ayudó a pagarlo.'),
('asuncion','Parroquia de la Asunción',-98.73016,20.12927,'Es el templo más antiguo de la ciudad. El primero, de 1553, era de adobe; el que ves hoy abrió en 1719.'),
('loreto','Hacienda de Loreto',-98.72837,20.13538,'Aquí se separaba la plata del mineral que salía de las minas. Mírala desde la calle y no entres sin permiso.'),
('ferrocarril','Centro Cultural del Ferrocarril',-98.74207,20.12182,'Fue la estación de tren de Pachuca, de gruesos muros de cantera. En 1999 renació como centro cultural.'),
('garza','Centro Cultural La Garza',-98.73382,20.12832,'Nació en 1725 como hospital de San Juan de Dios. Hoy es de la UAEH, y el reloj de su fachada se estrenó en 1897.'),
('rectoria','Torres de Rectoría',-98.79748,20.12455,'Son las oficinas centrales de la Universidad Autónoma del Estado de Hidalgo. Se construyeron en el año 2000, sobre la carretera a Actopan.'),
('victoria','La Victoria del Viento',-98.77129,20.08698,'Conmemora los 200 años de la Independencia, en 2010. Es obra de Bernardo Luis López Artasánchez y reúne 14 esculturas.'),
('sanfrancisco','Teatro San Francisco',-98.73029,20.1197,'Tiene fachada de cantera y se inauguró en 1993 con un concierto de la Orquesta Filarmónica del Bajío.'),
('polideportivo','Polideportivo Carlos Martínez Balmori',-98.70833,20.09266,'Es la arena techada de la UAEH, construida en 2001. Recibe basquetbol, voleibol y torneos nacionales.')]
for i,n,lo,la,f in F: out.append({'t':'l','i':i,'n':n,'f':f,'o':P(lo,la)})
parks={u['name']:tr(shapely.from_wkt(u['wkt'])).centroid for u in L('land_use') if u['name']}
# Secretos: el orden no debe cambiar (el avance guardado usa ese número). a: dibujo en arte.js
T=[('lampara','Lámpara de minero','Parque Ecologico de Loreto','Alumbraba los túneles antes de las lámparas eléctricas. Quemaba un gas que se forma al mezclar carburo con agua.','Ilumina donde nunca llega el sol.'),
('plata','Plata de Pachuca','Jardín de los Niños Héroes','Con plata creció la ciudad. Aquí Bartolomé de Medina desarrolló en el siglo XVI el beneficio de patio, que la separaba con mercurio.','Por ella llegó medio mundo a estos cerros.'),
('paste','Paste de papa dorado','Plaza de la Constitución','Brilla, pero no lo muerdas. El de verdad lo trajeron en el siglo XIX los mineros de Cornualles, y aquí le pusimos chile.','Huele a recién horneado, pero este no se come.'),
('casco','Casco de minero','Parque El Minero','Protegía la cabeza de quienes bajaban por la plata. Es también el símbolo de quien explora en esta app.','Sin esto, nadie baja.'),
('balon','Balón de los ingleses','Parque del Periodista','Mineros de Cornualles jugaban futbol aquí desde finales del siglo XIX. Por eso Pachuca se presume como la cuna del futbol mexicano.','Lo trajeron de lejos y todavía rueda los domingos.'),
('papalote','Papalote de la Bella Airosa','Parque Quetzalcóatl','A Pachuca le dicen la Bella Airosa por los vientos que entran por las cañadas del norte. Aquí un papalote casi se vuela solo.','Aquí nunca le falta con qué subir.'),
('tuza','Tuza dorada','Parque de la Ballena','Es la mascota de los Tuzos. La tuza es un roedor que vive excavando túneles, igual que los mineros.','Cava túneles y le va al equipo de casa.'),
('tenango','Tenango bordado','Plaza de los Tenangos','Este bordado otomí nació en Tenango de Doria, en la sierra de Hidalgo. Cada pieza se llena de animales y flores de colores.','Animales de colores que viven en hilo.'),
('barbacoa','Barbacoa en penca','Jardín El Maestro','Borrego envuelto en pencas de maguey y cocido durante horas en un horno bajo tierra. En Hidalgo es cosa seria, sobre todo en domingo.','Pasa la noche enterrada y sale para el desayuno.'),
('pintura','Bote del mural','Parque de Cubitos','Con botes como este se pintaron las 209 casas de Las Palmitas, el mural que se ve desde media ciudad.','Con muchos como este, un cerro cambió de color.'),
('campana','Campana del Reloj','Parque de la Familia','El Reloj Monumental tiene su propio carillón, el juego de campanas que marca las horas del centro desde 1910.','La escuchas todos los días, pero casi nunca la ves.'),
('pulque','Jarro de pulque','Parque del Palmar','Se hace con aguamiel, la savia del maguey, que fermenta sola. Hidalgo es de los estados que más producen.','Antes de ser bebida, fue savia.')]
for a,n,k,f,h in T:
    c=parks[k];o=[round(c.x),round(c.y)];assert LIM.contains(shapely.Point(o)),n
    out.append({'t':'x','a':a,'n':n,'f':f,'h':h,'o':o})
open('../mapa.json','w').write('[\n'+',\n'.join(json.dumps(o,ensure_ascii=False,separators=(',',':')) for o in out)+'\n]')
print(collections.Counter(o['t'] for o in out),sum(1 for s in S if s[1]),os.path.getsize('../mapa.json'))
g=[shapely.LineString(p) for c,pr,p,k in S if not pr]
tt=STRtree(g)
for o in out:
    if o['t'] in 'lxk': 
        p=shapely.Point(o['o']);i=tt.nearest(p);print(o['t'],o['n'],round(g[i].distance(p)),end='; ')

print();print('zonas',len(zones),'límite km2',round(LIM.area/1e6,1),'caja',X0,Y0,X1,Y1,'vértices',len(LIM.exterior.coords))
