# Extrae de Overture Maps (datos abiertos, OSM) la zona de Pachuca
import os,time,json,sys
from urllib.parse import urlparse
import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc
import shapely
fs_kw=dict(anonymous=True,region='us-west-2')
p=os.environ.get('HTTPS_PROXY')
if p:
    u=urlparse(p); o=dict(scheme=u.scheme or 'http',host=u.hostname,port=u.port)
    if u.username: o.update(username=u.username,password=u.password)
    fs_kw['proxy_options']=o
s=fs.S3FileSystem(**fs_kw)
R="overturemaps-us-west-2/release/2026-12-16.0/"
X0,X1,Y0,Y1=-98.88,-98.64,19.99,20.17
b=lambda k:pc.field('bbox',k)
F=(b('xmin')<X1)&(b('xmax')>X0)&(b('ymin')<Y1)&(b('ymax')>Y0)
T={'division_area':('theme=divisions/type=division_area',['id','names','subtype','class','division_id']),
'division':('theme=divisions/type=division',['id','names','subtype','class']),
'land_use':('theme=base/type=land_use',['id','names','subtype','class']),
'land':('theme=base/type=land',['id','names','subtype','class','elevation']),
'water':('theme=base/type=water',['id','names','subtype','class']),
'infra':('theme=base/type=infrastructure',['id','names','subtype','class']),
'segment':('theme=transportation/type=segment',['id','names','subtype','class','access_restrictions']),
'place':('theme=places/type=place',['id','names','taxonomy','confidence'])}
for n in sys.argv[1:] or T:
    path,cols=T[n];t=time.time()
    try:
        d=ds.dataset(R+path+'/',filesystem=s,format='parquet')
        r=d.to_table(columns=cols+['geometry'],filter=F).to_pylist()
        with open(n+'.json','w') as f:
            for x in r:
                nm=x.pop('names');x['name']=nm and nm['primary']
                if 'taxonomy' in x: k=x.pop('taxonomy');x['cat']=k and k['primary']
                x['wkt']=shapely.from_wkb(x.pop('geometry')).wkt
                f.write(json.dumps(x,ensure_ascii=False)+'\n')
        print(n,len(r),round(time.time()-t),flush=True)
    except Exception as e: print(n,'ERR',str(e)[:500],flush=True)
