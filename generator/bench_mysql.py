"""Paired MySQL benchmark: 2 warmups + 5 measured runs per query/variant."""
import csv,json,os,time
from pathlib import Path
import mysql.connector
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; PLANS=OUT/'plans'; PLANS.mkdir(parents=True,exist_ok=True)
H=6371000.0
HAV='(6371000*2*ASIN(SQRT(POWER(SIN(RADIANS({lat}-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS({lat}))*POWER(SIN(RADIANS({lon}-50.8235)/2),2))))'
# Shared point: Syktyvkar (lon,lat); 50 km; bbox used for R-tree prefilter in geo.
WKT50='POLYGON((49.80 61.20,51.85 61.20,51.85 62.14,49.80 62.14,49.80 61.20))'
WKT100='POLYGON((48.70 60.80,52.95 60.80,52.95 62.55,48.70 62.55,48.70 60.80))'
WKTBOX='POLYGON((50 61,52 61,52 62,50 62,50 61))'
QUERIES={
'01_radius':("SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326)) distance_m FROM pokemon WHERE MBRContains(ST_GeomFromText(%s,4326,'axis-order=long-lat'),geom) AND ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326))<=%s",(50.8235,61.6688,WKT50,50.8235,61.6688,50000),"SELECT record_id,name,"+HAV.format(lat='lat',lon='lon')+" distance_m FROM pokemon FORCE INDEX (ix_pokemon_lat_lon) WHERE lat BETWEEN %s AND %s AND lon BETWEEN %s AND %s AND "+HAV.format(lat='lat',lon='lon')+"<=%s",(61.20,62.14,49.80,51.85,50000)),
'02_knn':("SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326)) distance_m FROM pokemon ORDER BY distance_m LIMIT %s",(50.8235,61.6688,10),"SELECT record_id,name,"+HAV.format(lat='lat',lon='lon')+" distance_m FROM pokemon ORDER BY distance_m LIMIT %s",(10,)),
'03_bbox':("SELECT record_id,name,lat,lon FROM pokemon WHERE MBRIntersects(ST_GeomFromText(%s,4326,'axis-order=long-lat'),geom) AND lat BETWEEN %s AND %s AND lon BETWEEN %s AND %s",(WKTBOX,61.0,62.0,50.0,52.0),"SELECT record_id,name,lat,lon FROM pokemon FORCE INDEX (ix_pokemon_lat_lon) WHERE lat BETWEEN %s AND %s AND lon BETWEEN %s AND %s",(61.0,62.0,50.0,52.0)),
'04_knn_type_filter':("SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326)) distance_m FROM pokemon WHERE generation=%s ORDER BY distance_m LIMIT %s",(50.8235,61.6688,1,20),"SELECT record_id,name,"+HAV.format(lat='lat',lon='lon')+" distance_m FROM pokemon WHERE generation=%s ORDER BY distance_m LIMIT %s",(1,20)),
'05_radius_type_aggregate':("SELECT t.name,COUNT(*) n FROM pokemon p JOIN pokemon_type_link l USING(record_id) JOIN pokemon_type t USING(type_id) WHERE MBRContains(ST_GeomFromText(%s,4326,'axis-order=long-lat'),p.geom) AND ST_Distance_Sphere(p.geom,ST_SRID(POINT(%s,%s),4326))<=%s GROUP BY t.name",(WKT100,50.8235,61.6688,100000),"SELECT t.name,COUNT(*) n FROM pokemon p JOIN pokemon_type_link l USING(record_id) JOIN pokemon_type t USING(type_id) WHERE "+HAV.format(lat='p.lat',lon='p.lon')+"<=%s GROUP BY t.name",(100000,)),
'06_nearest_place':("SELECT p.record_id,p.name,(SELECT pl.name FROM place pl ORDER BY ST_Distance_Sphere(p.geom,pl.geom) LIMIT 1) nearest_place FROM pokemon p",(),"SELECT p.record_id,p.name,(SELECT pl.name FROM place pl ORDER BY (6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(p.lat-pl.lat)/2),2)+COS(RADIANS(pl.lat))*COS(RADIANS(p.lat))*POWER(SIN(RADIANS(p.lon-pl.lon)/2),2)))) LIMIT 1) nearest_place FROM pokemon p",()),
'07_grid_density':("SELECT FLOOR(lat/0.1)*0.1 cell_lat,FLOOR(lon/0.1)*0.1 cell_lon,COUNT(*) n FROM pokemon GROUP BY cell_lat,cell_lon",(),"SELECT FLOOR(lat/0.1)*0.1 cell_lat,FLOOR(lon/0.1)*0.1 cell_lon,COUNT(*) n FROM pokemon GROUP BY cell_lat,cell_lon",()),
'08_top_places':("SELECT pl.name,COUNT(*) n FROM pokemon p JOIN place pl USING(place_id) GROUP BY pl.place_id,pl.name ORDER BY n DESC LIMIT 10",(),"SELECT pl.name,COUNT(*) n FROM pokemon p JOIN place pl USING(place_id) GROUP BY pl.place_id,pl.name ORDER BY n DESC LIMIT 10",()),
'09_place_bbox_join':("SELECT pl.name,COUNT(p.record_id) n FROM place pl LEFT JOIN pokemon p ON p.lat BETWEEN pl.lat-0.05 AND pl.lat+0.05 AND p.lon BETWEEN pl.lon-0.08 AND pl.lon+0.08 GROUP BY pl.place_id,pl.name",(),"SELECT pl.name,COUNT(p.record_id) n FROM place pl LEFT JOIN pokemon p ON p.lat BETWEEN pl.lat-0.05 AND pl.lat+0.05 AND p.lon BETWEEN pl.lon-0.08 AND pl.lon+0.08 GROUP BY pl.place_id,pl.name",()),
'10_combined':("SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326)) distance_m FROM pokemon WHERE generation=%s AND MBRContains(ST_GeomFromText(%s,4326,'axis-order=long-lat'),geom) AND ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326))<=%s ORDER BY distance_m LIMIT %s",(50.8235,61.6688,1,WKT50,50.8235,61.6688,50000,25),"SELECT record_id,name,"+HAV.format(lat='lat',lon='lon')+" distance_m FROM pokemon FORCE INDEX (ix_pokemon_lat_lon) WHERE generation=%s AND lat BETWEEN %s AND %s AND lon BETWEEN %s AND %s AND "+HAV.format(lat='lat',lon='lon')+"<=%s ORDER BY distance_m LIMIT %s",(1,61.20,62.14,49.80,51.85,50000,25)),
}
def connect(db):return mysql.connector.connect(host=os.getenv('MYSQL_HOST','127.0.0.1'),port=int(os.getenv('MYSQL_PORT','3306')),user=os.getenv('MYSQL_USER','root'),password=os.getenv('MYSQL_PASSWORD',''),database=db)
def main():
 out=[]
 for qid,(qg,pg,qn,pn) in QUERIES.items():
  for variant,sql,params in [('geo',qg,pg),('nogeo',qn,pn)]:
   cn=connect('dataset_'+variant); cur=cn.cursor(prepared=True)
   qfile=ROOT/'queries'/variant/f'{qid}.sql'; qfile.parent.mkdir(parents=True,exist_ok=True)
   qfile.write_text(f'-- Params: {params!r}\n-- Prepared SQL; business question: {qid}\n{sql};\n',encoding='utf8')
   try:
    cur.execute('EXPLAIN FORMAT=JSON '+sql,params); planrow=cur.fetchone(); plan=planrow[0] if planrow else '{}'
    (PLANS/f'{qid}_{variant}.json').write_text(plan if isinstance(plan,str) else json.dumps(plan,ensure_ascii=False,indent=2),encoding='utf8')
    for run in range(-1,6):
     # -1,-2 are warmups; runs 1..5 are saved measurements.
     if run in (-1,0): pass
     start=time.perf_counter();cur.execute(sql,params); rows=cur.fetchall(); elapsed=(time.perf_counter()-start)*1000
     if not rows: raise RuntimeError(f'{qid}/{variant} returned 0 rows; revise identical parameters before reporting.')
     if run>=1:out.append({'query_id':qid,'variant':variant,'run':run,'time_ms':round(elapsed,4),'rows':len(rows),'plan_file':f'results/plans/{qid}_{variant}.json'})
   finally:cur.close();cn.close()
 with (OUT/'measurements.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['query_id','variant','run','time_ms','rows','plan_file']);w.writeheader();w.writerows(out)
 # Summary statistics for convenience.
 from statistics import median
 stats=[]
 for q in QUERIES:
  for v in ('geo','nogeo'):
   x=[r['time_ms'] for r in out if r['query_id']==q and r['variant']==v]
   if x:stats.append({'query_id':q,'variant':v,'min_ms':min(x),'median_ms':median(x),'max_ms':max(x),'rows':next(r['rows'] for r in out if r['query_id']==q and r['variant']==v)})
 with (OUT/'summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=['query_id','variant','min_ms','median_ms','max_ms','rows']);w.writeheader();w.writerows(stats)
 print(f'Benchmark complete: {len(out)} measurements in results/measurements.csv; plans in results/plans; summary in results/summary.csv')
if __name__=='__main__':main()
