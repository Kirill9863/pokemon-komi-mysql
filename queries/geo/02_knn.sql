-- Params: (50.8235, 61.6688, 10)
-- Prepared SQL; business question: 02_knn
SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326)) distance_m FROM pokemon ORDER BY distance_m LIMIT %s;
