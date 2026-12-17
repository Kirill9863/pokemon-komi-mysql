-- Params: (10,)
-- Prepared SQL; business question: 02_knn
SELECT record_id,name,(6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(lat-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS(lat))*POWER(SIN(RADIANS(lon-50.8235)/2),2)))) distance_m FROM pokemon ORDER BY distance_m LIMIT %s;
