-- Params: (50.8235, 61.6688, 1, 20)
-- Prepared SQL; business question: 04_knn_type_filter
SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(%s,%s),4326)) distance_m FROM pokemon WHERE generation=%s ORDER BY distance_m LIMIT %s;
