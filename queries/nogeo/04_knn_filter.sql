-- Бизнес-вопрос: ближайшие 20 представителей поколения 1; результат: до 20.
SELECT record_id,name,(6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(lat-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS(lat))*POWER(SIN(RADIANS(lon-50.8235)/2),2)))) AS distance_m FROM pokemon WHERE generation=1 ORDER BY distance_m LIMIT 20;
