-- Params: ()
-- Prepared SQL; business question: 09_place_bbox_join
SELECT pl.name,COUNT(p.record_id) n FROM place pl LEFT JOIN pokemon p ON p.lat BETWEEN pl.lat-0.05 AND pl.lat+0.05 AND p.lon BETWEEN pl.lon-0.08 AND pl.lon+0.08 GROUP BY pl.place_id,pl.name;
