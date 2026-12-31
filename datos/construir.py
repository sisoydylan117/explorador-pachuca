# Convierte los datos abiertos en mapa.json (coordenadas locales en metros)
import json,math,collections,os
import shapely
from shapely.ops import voronoi_diagram,unary_union
from shapely.strtree import STRtree
LON0,LAT0=-98.74,20.095
KX=111320*math.cos(math.radians(LAT0));KY=110700
def P(lon,lat): return (round((lon-LON0)*KX),round((LAT0-lat)*KY))
L=lambda n:[json.loads(l) for l in open(n+'.json')]
X0,Y0=P(-98.80,20.16);X1,Y1=P(-98.68,20.03)
box=shapely.box(X0,Y0,X1,Y1)
tr=lambda g:shapely.transform(g,lambda a:[[ (p[0]-LON0)*KX,(LAT0-p[1])*KY] for p in a])
out=[{'t':'meta','lon0':LON0,'lat0':LAT0,'kx':KX,'ky':KY,'b':[X0,Y0,X1,Y1]}]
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
    if len(pts)<2 or not all(X0<=x<=X1 and Y0<=y<=Y1 for x,y in pts): continue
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
        if g.is_valid and box.contains(g) and g.area>300:
            for p in polys(g): out.append({'t':'p','x':flat(p.exterior.coords)})
# colonias: puntos -> zonas aproximadas (Voronoi, máx. 900 m)
streets=unary_union([shapely.LineString(p) for c,pr,p,k in S if not pr and c<3])
tree=STRtree(list(streets.geoms))
SKIP={'Pachuca','Pachuca de Soto','Mineral de la Reforma','Plaza del Libro Trillas','Plaza Gral. Pedro María Anaya','Plaza Principal','Privada Rio Nazas','Aniceto Ortega','C. de las Animas'}
FIX={'GORRIONES':'Gorriones','Los Cripreses':'Los Cipreses','Camelia (Barrio la Camelia)':'La Camelia','El Bordo (Barrio del Bordo)':'El Bordo','Nva. Francisco I. Madero':'Nueva Francisco I. Madero','Amp. Santa Julia 3ra sección':'Santa Julia 3.ª sección','2da. sección Lomas Residencial Pachuca':'Lomas Residencial, 2.ª sección'}
Z=[];seen=set()
for d in L('division'):
    n=d['name']
    if d['subtype']=='county' or n in SKIP or n in seen: continue
    g=shapely.from_wkt(d['wkt']);p=P(g.x,g.y)
    if not(X0<p[0]<X1 and Y0<p[1]<Y1) or any(math.dist(p,z[1])<140 for z in Z): continue
    seen.add(n);Z.append((FIX.get(n,n),p))
V=polys(voronoi_diagram(shapely.MultiPoint([z[1] for z in Z]),envelope=box))
zones=[]
for n,p in Z:
    pt=shapely.Point(p);v=next(v for v in V if v.covers(pt))
    g=v.intersection(pt.buffer(900)).intersection(box)
    ln=sum(shapely.intersection(tree.geometries[i],g).length for i in tree.query(g))
    if ln>=1500: zones.append((n,p,g,ln))
cols=[]
for i,z in enumerate(zones):
    near=[cols[j] for j in range(i) if zones[j][2].distance(z[2])<5]
    cols.append(min(range(6),key=lambda k:(near.count(k),cols.count(k))))
for (n,p,g,ln),c in zip(zones,cols):
    out.append({'t':'z','n':n,'o':p,'c':c,'x':flat(g.exterior.simplify(3).coords)})
for l in L('land'):
    if l['class']=='peak' and l['elevation']:
        g=shapely.from_wkt(l['wkt']);p=P(g.x,g.y)
        if X0<p[0]<X1 and Y0<p[1]<Y1: out.append({'t':'k','n':l['name'],'e':l['elevation'],'o':p})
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
('parque','Parque Hidalgo',-98.73266,20.11929,'Uno de los parques más conocidos de la ciudad, a unos pasos del ex convento de San Francisco.')]
for i,n,lo,la,f in F: out.append({'t':'l','i':i,'n':n,'f':f,'o':P(lo,la)})
parks={u['name']:tr(shapely.from_wkt(u['wkt'])).centroid for u in L('land_use') if u['name']}
T=[('Lámpara de carburo','Parque Ecologico de Loreto'),('Moneda de plata','Jardín de los Niños Héroes'),('Paste de oro','Plaza de la Constitución'),('Casco de minero','Parque El Minero'),('Silbato del árbitro','Parque del Periodista'),('Rehilete de papel','Parque Quetzalcóatl'),('Hueso de ballena','Parque de la Ballena'),('Tenango bordado','Plaza de los Tenangos'),('Brújula inglesa','Jardín El Maestro'),('Bote de pintura','Parque de Cubitos'),('Cuerda de reloj','Parque de la Familia'),('Mapa rasgado','Parque del Palmar')]
for n,k in T:
    if k not in parks: print('falta',k);continue
    c=parks[k];out.append({'t':'x','n':n,'o':[round(c.x),round(c.y)]})

open('../mapa.json','w').write('[\n'+',\n'.join(json.dumps(o,ensure_ascii=False,separators=(',',':')) for o in out)+'\n]')
print(collections.Counter(o['t'] for o in out),sum(1 for s in S if s[1]),os.path.getsize('../mapa.json'))
g=[shapely.LineString(p) for c,pr,p,k in S if not pr]
tt=STRtree(g)
for o in out:
    if o['t'] in 'lxk': 
        p=shapely.Point(o['o']);i=tt.nearest(p);print(o['t'],o['n'],round(g[i].distance(p)),end='; ')
