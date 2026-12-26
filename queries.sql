-- Run one at a time in QGIS: DB Manager > Virtual Layers > SQL Window

-- Q1: Yearly area change of Lake Burdur (SDG 6.6.1)
SELECT w.year, w.area_km2,
       ROUND(100.0*(w.area_km2 - l.reference_area_km2)/l.reference_area_km2, 2) AS change_percent
FROM water_extent w JOIN lake l ON l.lake_id = w.lake_id
WHERE l.lake_id = 1342
ORDER BY w.year;

-- Q2: Ten lakes with the largest area loss between 2000 and 2021
SELECT l.name, a.area_km2 AS area_2000, b.area_km2 AS area_2021,
       ROUND(100.0*(a.area_km2 - b.area_km2)/a.area_km2, 2) AS loss_percent
FROM lake l
JOIN water_extent a ON a.lake_id = l.lake_id AND a.year = 2000
JOIN water_extent b ON b.lake_id = l.lake_id AND b.year = 2021
ORDER BY loss_percent DESC
LIMIT 10;

-- Q3: High severity alerts that are still open
SELECT l.name, w.year, a.loss_percent, a.status
FROM alert a
JOIN water_extent w ON w.extent_id = a.extent_id
JOIN lake l ON l.lake_id = w.lake_id
WHERE a.severity = 'High' AND a.status IN ('Created','UnderReview','Confirmed')
ORDER BY a.loss_percent DESC;

-- Q4: Unlicensed wells within 2 km of Lake Burdur (spatial)
SELECT w.well_id, w.depth_m,
       ROUND(ST_Distance(ST_Transform(w.geometry, 32636), ST_Transform(l.geometry, 32636))) AS distance_m,
       w.geometry
FROM well w JOIN lake l ON l.lake_id = w.lake_id
WHERE l.lake_id = 1342 AND w.licensed = 0
  AND ST_Distance(ST_Transform(w.geometry, 32636), ST_Transform(l.geometry, 32636)) <= 2000
ORDER BY distance_m;

-- Q5: Irrigated parcel area around Lake Burdur by irrigation method (spatial)
SELECT irrigation_method, COUNT(*) AS parcels,
       ROUND(SUM(ST_Area(ST_Transform(geometry, 32636)))/10000, 1) AS area_ha
FROM parcel
WHERE lake_id = 1342
GROUP BY irrigation_method
ORDER BY area_ha DESC;

-- Q6: Verified field observations per lake
SELECT l.name, o.description, COUNT(*) AS reports
FROM field_observation o JOIN lake l ON l.lake_id = o.lake_id
WHERE o.status = 'Verified'
GROUP BY l.lake_id, l.name, o.description
ORDER BY reports DESC
LIMIT 15;
