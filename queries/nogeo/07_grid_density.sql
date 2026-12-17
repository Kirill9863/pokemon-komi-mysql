-- Params: ()
-- Prepared SQL; business question: 07_grid_density
SELECT FLOOR(lat/0.1)*0.1 cell_lat,FLOOR(lon/0.1)*0.1 cell_lon,COUNT(*) n FROM pokemon GROUP BY cell_lat,cell_lon;
