-- Params: ('POLYGON((50 61,52 61,52 62,50 62,50 61))', 61.0, 62.0, 50.0, 52.0)
-- Prepared SQL; business question: 03_bbox
SELECT record_id,name,lat,lon FROM pokemon WHERE MBRIntersects(ST_GeomFromText(%s,4326,'axis-order=long-lat'),geom) AND lat BETWEEN %s AND %s AND lon BETWEEN %s AND %s;
