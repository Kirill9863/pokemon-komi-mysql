-- Бизнес-вопрос: число видов в 100 км; результат: группы типов.
SELECT t.name,COUNT(*) AS n FROM pokemon p JOIN pokemon_type_link l USING(record_id) JOIN pokemon_type t USING(type_id) WHERE (6371000*2*ASIN(SQRT(POWER(SIN(RADIANS(p.lat-61.6688)/2),2)+COS(RADIANS(61.6688))*COS(RADIANS(p.lat))*POWER(SIN(RADIANS(p.lon-50.8235)/2),2))))<=100000 GROUP BY t.name;
