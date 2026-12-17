-- Params: ()
-- Prepared SQL; business question: 06_nearest_place
SELECT p.record_id,p.name,(SELECT pl.name FROM place pl ORDER BY (6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(p.lat-pl.lat)/2),2)+COS(RADIANS(pl.lat))*COS(RADIANS(p.lat))*POWER(SIN(RADIANS(p.lon-pl.lon)/2),2)))) LIMIT 1) nearest_place FROM pokemon p;
