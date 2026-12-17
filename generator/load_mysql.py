"""Загрузка CSV в dataset_geo и dataset_nogeo. Запуск из корня проекта."""
import argparse, csv, os, time
from pathlib import Path
import mysql.connector
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'data'
COMMON=['name','name_ru','number','level','hp','attack','defense','sp_atk','sp_def','speed','height_m','weight_kg','generation','rarity','spawn_chance','habitat','image_url','first_appearance','description','lat','lon']

def read_csv(name):
    with (DATA/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def val(v):
    return None if v=='' else v

def run_variant(variant, reset):
    db=f'dataset_{variant}'
    conn=mysql.connector.connect(host=os.getenv('MYSQL_HOST','127.0.0.1'),port=int(os.getenv('MYSQL_PORT','3306')),user=os.getenv('MYSQL_USER','root'),password=os.getenv('MYSQL_PASSWORD',''))
    cur=conn.cursor()
    if reset:
        cur.execute(f'DROP DATABASE IF EXISTS `{db}`');conn.commit()
    ddl=(ROOT/'ddl'/f'{variant}_schema.sql').read_text(encoding='utf-8')
    for statement in ddl.split(';'):
        statement='\n'.join(line for line in statement.splitlines() if not line.strip().startswith('--')).strip()
        if statement:cur.execute(statement)
    conn.commit();cur.execute(f'USE `{db}`')
    cur.execute('SELECT COUNT(*) FROM pokemon');
    if cur.fetchone()[0]: raise RuntimeError(f'{db}.pokemon не пуста; повторный импорт запрещён. Для полной перезагрузки запустите с --reset (удалит только dataset_geo/nogeo).')
    places=read_csv('places.csv'); records=read_csv('records.csv'); attrs=read_csv('record_attributes.csv')
    # Clip all loaded coordinates to source bounds. The input JSON has one original point just beyond maxlon.
    changed_records=False
    for r in records:
        old=(float(r['lon']),float(r['lat']))
        r['lon']=str(max(48.6812,min(64.0467,old[0])))
        r['lat']=str(max(59.5845,min(67.5212,old[1])))
        changed_records |= old != (float(r['lon']),float(r['lat']))
    if changed_records:
        with (DATA/'records.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]));w.writeheader();w.writerows(records)
        print('records.csv: out-of-bounds point(s) clipped to dataset bounds and saved; original source.json remains unchanged.')
    # Clip place centers to the source dataset bounds (the Komi bounds are narrower than two town centers).
    changed=False
    for p in places:
        old=(float(p['lon']),float(p['lat']))
        p['lon']=str(max(48.6812,min(64.0467,old[0])))
        p['lat']=str(max(59.5845,min(67.5212,old[1])))
        changed |= old != (float(p['lon']),float(p['lat']))
    if changed:
        with (DATA/'places.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=['name','lon','lat']);w.writeheader();w.writerows(places)
        print('places.csv: centers outside original bounds were clipped to the dataset bounds and saved.')
    started=time.perf_counter()
    if variant=='geo':
        cur.executemany('INSERT INTO place(name,lat,lon,geom) VALUES(%s,%s,%s,ST_SRID(POINT(%s,%s),4326))',[(p['name'],p['lat'],p['lon'],p['lon'],p['lat']) for p in places])
    else:cur.executemany('INSERT INTO place(name,lat,lon) VALUES(%s,%s,%s)',[(p['name'],p['lat'],p['lon']) for p in places])
    cur.execute('SELECT place_id,name FROM place'); place_ids={n:i for i,n in cur.fetchall()}
    fields=['record_id','place_id']+COMMON
    if variant=='geo':
        cols=','.join(fields+['geom']); marks=','.join(['%s']*(len(fields))+['ST_SRID(POINT(%s,%s),4326)'])
        sql=f'INSERT INTO pokemon({cols}) VALUES({marks})'
        def row(r):return [r['id'],place_ids[r['town']]]+[val(r['date'] if k=='first_appearance' else r[k]) for k in COMMON]+[r['lon'],r['lat']]
    else:
        cols=','.join(fields);marks=','.join(['%s']*len(fields));sql=f'INSERT INTO pokemon({cols}) VALUES({marks})'
        def row(r):return [r['id'],place_ids[r['town']]]+[val(r['date'] if k=='first_appearance' else r[k]) for k in COMMON]
    for start in range(0,len(records),1000):cur.executemany(sql,[row(r) for r in records[start:start+1000]])
    type_names=sorted({a['value'] for a in attrs if a['kind']=='type'}); ability_names=sorted({a['value'] for a in attrs if a['kind']=='ability'})
    cur.executemany('INSERT INTO pokemon_type(name) VALUES(%s)',[(x,) for x in type_names]);cur.executemany('INSERT INTO ability(name) VALUES(%s)',[(x,) for x in ability_names])
    cur.execute('SELECT type_id,name FROM pokemon_type'); type_ids={n:i for i,n in cur.fetchall()};cur.execute('SELECT ability_id,name FROM ability'); ability_ids={n:i for i,n in cur.fetchall()}
    tlinks=[]; alinks=[]
    for a in attrs:
        if a['kind']=='type':tlinks.append((a['record_id'],type_ids[a['value']]))
        elif a['kind']=='ability':alinks.append((a['record_id'],ability_ids[a['value']]))
    for start in range(0,len(tlinks),2000):cur.executemany('INSERT INTO pokemon_type_link(record_id,type_id) VALUES(%s,%s)',tlinks[start:start+2000])
    for start in range(0,len(alinks),2000):cur.executemany('INSERT INTO pokemon_ability(record_id,ability_id) VALUES(%s,%s)',alinks[start:start+2000])
    conn.commit()
    for table in ('place','pokemon_type','ability','pokemon','pokemon_type_link','pokemon_ability'):
        cur.execute(f'ANALYZE TABLE {table}')
        cur.fetchall()  # ANALYZE TABLE returns a status row; consume it before the next command.
    conn.commit();elapsed=(time.perf_counter()-started)*1000
    cur.execute('SELECT COUNT(*) FROM pokemon');count=cur.fetchone()[0]
    cur.execute('SELECT COUNT(DISTINCT place_id) FROM pokemon');place_count=cur.fetchone()[0]
    print(f'{db}: loaded={count}; places_covered={place_count}; load_ms={elapsed:.1f}')
    cur.close();conn.close()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--reset',action='store_true',help='удалить и пересоздать только dataset_geo и dataset_nogeo');args=ap.parse_args()
    for v in ('nogeo','geo'):run_variant(v,args.reset)
if __name__=='__main__':main()
