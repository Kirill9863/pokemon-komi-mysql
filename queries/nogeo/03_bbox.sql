-- Params: (61.0, 62.0, 50.0, 52.0)
-- Prepared SQL; business question: 03_bbox
SELECT record_id,name,lat,lon FROM pokemon FORCE INDEX (ix_pokemon_lat_lon) WHERE lat BETWEEN %s AND %s AND lon BETWEEN %s AND %s;
