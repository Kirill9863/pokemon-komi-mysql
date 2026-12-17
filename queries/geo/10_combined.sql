-- Params: (50.8235, 61.6688, 1, 'POLYGON((49.80 61.20,51.85 61.20,51.85 62.14,49.80 62.14,49.80 61.20))', 50.8235, 61.6688, 50000, 25)
-- Prepared SQL; business question: 10_combined
SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326)) distance_m FROM pokemon WHERE generation=%s AND MBRContains(ST_GeomFromText(%s,4326,'axis-order=long-lat'),geom) AND ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326))<=%s ORDER BY distance_m LIMIT %s;
