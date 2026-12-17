-- Params: (100000,)
-- Prepared SQL; business question: 05_radius_type_aggregate
SELECT t.name,COUNT(*) n FROM pokemon p JOIN pokemon_type_link l USING(record_id) JOIN pokemon_type t USING(type_id) WHERE (6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(p.lat-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS(p.lat))*POWER(SIN(RADIANS(p.lon-50.8235)/2),2))))<=%s GROUP BY t.name;
