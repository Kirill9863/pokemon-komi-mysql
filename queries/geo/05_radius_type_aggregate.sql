-- Params: ('POLYGON((48.70 60.80,52.95 60.80,52.95 62.55,48.70 62.55,48.70 60.80))', 50.8235, 61.6688, 100000)
-- Prepared SQL; business question: 05_radius_type_aggregate
SELECT t.name,COUNT(*) n FROM pokemon p JOIN pokemon_type_link l USING(record_id) JOIN pokemon_type t USING(type_id) WHERE MBRContains(ST_GeomFromText(%s,4326,'axis-order=long-lat'),p.geom) AND ST_Distance_Sphere(p.geom,ST_SRID(POINT(%s,%s),4326))<=%s GROUP BY t.name;
