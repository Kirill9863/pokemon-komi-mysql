-- Params: (1, 20)
-- Prepared SQL; business question: 04_knn_type_filter
SELECT record_id,name,(6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(lat-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS(lat))*POWER(SIN(RADIANS(lon-50.8235)/2),2)))) distance_m FROM pokemon WHERE generation=%s ORDER BY distance_m LIMIT %s;
