-- Params: (1, 61.2, 62.14, 49.8, 51.85, 50000, 25)
-- Prepared SQL; business question: 10_combined
SELECT record_id,name,(6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(lat-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS(lat))*POWER(SIN(RADIANS(lon-50.8235)/2),2)))) distance_m FROM pokemon FORCE INDEX (ix_pokemon_lat_lon) WHERE generation=%s AND lat BETWEEN %s AND %s AND lon BETWEEN %s AND %s AND (6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(lat-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS(lat))*POWER(SIN(RADIANS(lon-50.8235)/2),2))))<=%s ORDER BY distance_m LIMIT %s;
