-- Params: ()
-- Prepared SQL; business question: 08_top_places
SELECT pl.name,COUNT(*) n FROM pokemon p JOIN place pl USING(place_id) GROUP BY pl.place_id,pl.name ORDER BY n DESC LIMIT 10;
