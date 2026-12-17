-- Params: ()
-- Prepared SQL; business question: 06_nearest_place
SELECT p.record_id,p.name,(SELECT pl.name FROM place pl ORDER BY ST_Distance_Sphere(p.geom,pl.geom) LIMIT 1) nearest_place FROM pokemon p;
