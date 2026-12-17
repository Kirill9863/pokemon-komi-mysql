-- Бизнес-вопрос: число видов в 100 км; результат: группы типов.
SELECT t.name,COUNT(*) AS n FROM pokemon p JOIN pokemon_type_link l USING(record_id) JOIN pokemon_type t USING(type_id) WHERE ST_Distance_Sphere(p.geom,ST_SRID(POINT(50.8235,61.6688),4326))<=100000 GROUP BY t.name;
