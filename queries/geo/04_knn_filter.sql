-- Бизнес-вопрос: ближайшие 20 представителей поколения 1; результат: до 20.
SELECT record_id,name,ST_Distance_Sphere(geom,ST_SRID(POINT(50.8235,61.6688),4326)) AS distance_m FROM pokemon WHERE generation=1 ORDER BY distance_m LIMIT 20;
