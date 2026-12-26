"""Builds lake_monitoring.gpkg: real lakes (HydroLAKES) + artificial records."""
import sys, random, datetime as dt
import pandas as pd, geopandas as gpd, pyogrio
from shapely.geometry import Point, box

random.seed(352)
src = sys.argv[1] if len(sys.argv) > 1 else "turkey_lakes.gpkg"
out = "lake_monitoring.gpkg"
raw = gpd.read_file(src)
lake = gpd.GeoDataFrame({
    "lake_id": raw.Hylak_id.astype(int),
    "name": raw.Lake_name.fillna("Unnamed"),
    "reference_area_km2": raw.Lake_area.astype(float),
}, geometry=raw.geometry, crs=raw.crs)

roles = ["DSI Expert"]*30 + ["Field Officer"]*50 + ["Farmer"]*90 + ["Researcher"]*20 + ["Local Authority"]*10
users = pd.DataFrame({"user_id": range(1, 201),
    "full_name": [f"User {i:03d}" for i in range(1, 201)], "role": roles})
ids = lambda r: users[users.role == r].user_id.tolist()

BURDUR = 1342
top = lake.nlargest(50, "reference_area_km2")
if BURDUR not in top.lake_id.values: raise SystemExit("Burdur not found")

ext = []
for r in top.itertuples():
    total = 0.35 if r.lake_id == BURDUR else random.uniform(0.02, 0.30)
    for k, year in enumerate(range(2000, 2022)):
        area = r.reference_area_km2 * (1 - total*k/21 + random.uniform(-0.015, 0.015))
        ext.append((len(ext)+1, r.lake_id, year, round(area, 2), "synthetic"))
ext = pd.DataFrame(ext, columns=["extent_id","lake_id","year","area_km2","source"])

ref = dict(zip(lake.lake_id, lake.reference_area_km2))
alerts = []
for r in ext.itertuples():
    loss = 100*(ref[r.lake_id]-r.area_km2)/ref[r.lake_id]
    if loss >= 8:
        status = random.choice(["Created","UnderReview","Confirmed","Rejected","ActionTaken","Closed"])
        alerts.append((len(alerts)+1, r.extent_id,
            None if status == "Created" else random.choice(ids("DSI Expert")),
            round(loss, 2), "High" if loss >= 20 else "Medium" if loss >= 12 else "Low", status))
alert = pd.DataFrame(alerts, columns=["alert_id","extent_id","reviewer_id","loss_percent","severity","status"])
alert["reviewer_id"] = alert.reviewer_id.astype("Int64")

geom = dict(zip(lake.lake_id, lake.geometry))
others = [i for i in top.lake_id if i != BURDUR]

def near_lake():
    """Random lake and a point on land, at most about 5 km from its shore."""
    lid = BURDUR if random.random() < 0.5 else random.choice(others)
    g = geom[lid]
    ring = g.buffer(0.05).difference(g.buffer(0.003))
    x0, y0, x1, y1 = ring.bounds
    while True:
        p = Point(random.uniform(x0, x1), random.uniform(y0, y1))
        if ring.contains(p): return lid, p

wells, parcels, obs = [], [], []
farmers, officers = ids("Farmer"), ids("Field Officer")
for i in range(1, 301):
    lid, p = near_lake()
    wells.append(dict(well_id=i, lake_id=lid, depth_m=round(random.uniform(20, 200), 1),
                      licensed=random.random() < 0.7, geometry=p))
    lid, p = near_lake()
    d = random.uniform(0.0008, 0.0025)
    parcels.append(dict(parcel_id=i, lake_id=lid, owner_id=random.choice(farmers),
        crop_type=random.choice(["Wheat","Barley","Sugar beet","Maize","Alfalfa"]),
        irrigation_method=random.choice(["Flood","Sprinkler","Drip"]),
        geometry=box(p.x-d, p.y-d, p.x+d, p.y+d)))
    lid, p = near_lake()
    obs.append(dict(observation_id=i, lake_id=lid, user_id=random.choice(officers),
        observed_on=str(dt.date(2021,1,1)+dt.timedelta(random.randrange(365))),
        description=random.choice(["Shoreline retreat","Dry lake bed","Unregistered pumping","Algal bloom","Dead fish"]),
        status=random.choice(["Pending","Verified","Rejected"]), geometry=p))

import os
if os.path.exists(out): os.remove(out)
lake.to_file(out, layer="lake", driver="GPKG")
for name, rows in [("well", wells), ("parcel", parcels), ("field_observation", obs)]:
    gpd.GeoDataFrame(rows, crs=lake.crs).to_file(out, layer=name, driver="GPKG")
for name, df in [("app_user", users), ("water_extent", ext), ("alert", alert)]:
    pyogrio.write_dataframe(df, out, layer=name, driver="GPKG")
for n, d in [("lake",lake),("app_user",users),("water_extent",ext),("alert",alert),("well",wells),("parcel",parcels),("field_observation",obs)]:
    print(n, len(d))
