#!/usr/bin/env python3
"""Free Sentinel-2 port colour experiment; never creates signals or trades.

The fixed sample is only a small rectangle in the Port of Los Angeles, not the
whole port and not a labelled container mask. Historical imagery is downloaded
now, so this is not evidence that the data was available to a past decision.
"""
from __future__ import annotations

import argparse
import calendar
from datetime import datetime, timezone
import hashlib
import json
import math
from urllib.parse import urlencode
from urllib.request import urlopen

BBOX = (-118.250, 33.722, -118.229, 33.741)
WIDTH, HEIGHT = 210, 190
# Fixed before comparing the monthly series. Pixel coordinates refer to the
# same WGS84 crop and fixed output grid for every scene.
ROI = (0, 100, 95, 145)
ASSETS = ("B04", "B03", "B02", "SCL")
SEARCH = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
CROP = "https://planetarycomputer.microsoft.com/api/data/v1/item/bbox/" + ",".join(map(str, BBOX)) + "/210x190.tif"
MAX_CATALOG = 5_000_000
MAX_IMAGE = 8_000_000


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def measure_pixels(pixels):
    """Mean B04-B03 over valid land, not a container count or trading signal."""
    if not pixels:
        raise ValueError("Empty fixed region")
    valid, clear, delta = 0, 0, 0
    for red, green, blue, scl, alpha in pixels:
        if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in (red, green, blue, scl, alpha)):
            raise ValueError("Malformed raster value")
        if alpha and scl in (4, 5, 6):
            clear += 1
        if alpha and scl == 5 and min(red, green, blue) > 0:
            valid += 1
            delta += red - green
    clear_fraction = clear / len(pixels)
    valid_fraction = valid / len(pixels)
    # Missing pixels count against both denominators. A cloudy or mostly-water
    # sample fails closed instead of being imputed or called a parking signal.
    sufficient = clear_fraction >= .9 and valid_fraction >= .8
    return {"total_pixels": len(pixels), "clear_fraction": round(clear_fraction, 6),
            "valid_land_fraction": round(valid_fraction, 6),
            "mean_red_minus_green_scaled": round(delta / valid / 10000, 8) if sufficient else None,
            "quality": "research_only" if sufficient else "insufficient_clear_land"}


def measure_tiff(raw):
    import numpy as np
    from rasterio.io import MemoryFile
    from rasterio.crs import CRS
    from rasterio.windows import Window
    if not isinstance(raw, bytes) or len(raw) > MAX_IMAGE:
        raise ValueError("Unexpected raster size")
    with MemoryFile(raw) as mem, mem.open() as image:
        if (image.width != WIDTH or image.height != HEIGHT or image.count != 5
                or image.crs != CRS.from_epsg(4326)
                or any(abs(a-b) > 1e-6 for a,b in zip(image.bounds, BBOX))):
            raise ValueError("Unexpected raster grid or bounds")
        x0,y0,x1,y1 = ROI
        block = image.read(window=Window(x0,y0,x1-x0,y1-y0))
        if block.shape != (5,y1-y0,x1-x0) or not np.issubdtype(block.dtype, np.integer):
            raise ValueError("Unexpected band layout")
        return measure_pixels([tuple(int(v) for v in values) for values in block.reshape(5,-1).T])


def _get(url, limit, opener=urlopen):
    with opener(url, timeout=40) as response:
        raw = response.read(limit + 1)
    if len(raw) > limit:
        raise ValueError("Public source response too large")
    return raw


def _timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("UTC timestamp required")
    return parsed.astimezone(timezone.utc)


def collect_month(year, month, *, opener=urlopen, clock=None):
    """Record one fully acquired, current download for a completed month."""
    now = (clock or (lambda: datetime.now(timezone.utc)))()
    end_day = calendar.monthrange(year, month)[1]
    query = urlencode({"collections":"sentinel-2-l2a", "bbox":",".join(map(str,BBOX)),
        "datetime":f"{year:04d}-{month:02d}-01T00:00:00Z/{year:04d}-{month:02d}-{end_day:02d}T23:59:59Z",
        "limit":100})
    catalog_raw = _get(SEARCH + "?" + query, MAX_CATALOG, opener)
    catalog = json.loads(catalog_raw)
    if catalog.get("type") != "FeatureCollection" or not isinstance(catalog.get("features"), list):
        raise ValueError("Bad satellite catalogue")
    if any(link.get("rel") == "next" for link in catalog.get("links", [])) or len(catalog["features"]) >= 100:
        raise ValueError("Catalogue pagination is incomplete")
    candidates = []
    for item in catalog["features"]:
        p = item.get("properties", {})
        item_id = item.get("id", "")
        try:
            captured = _timestamp(p["datetime"])
            generated = _timestamp(p["s2:generation_time"])
        except (KeyError, ValueError, TypeError):
            continue
        if (not item_id.startswith("S2") or not all(c.isalnum() or c in "_-" for c in item_id)
                or captured.year != year or captured.month != month or captured > now or generated > now
                or not all(k in item.get("assets", {}) for k in ASSETS)):
            continue
        candidates.append((captured, item_id, item, generated))
    candidates.sort(key=lambda x:(x[0],x[1]), reverse=True)
    for captured, item_id, item, generated in candidates:
        crop_query = [("collection","sentinel-2-l2a"),("item",item_id)] + [("assets",a) for a in ASSETS]
        raster_raw = _get(CROP + "?" + urlencode(crop_query), MAX_IMAGE, opener)
        result = measure_tiff(raster_raw)
        if result["quality"] != "research_only":
            continue
        observed = (clock or (lambda: datetime.now(timezone.utc)))()
        if observed < now or observed < captured or observed < generated:
            raise ValueError("Impossible observation timestamp")
        return {"month":f"{year:04d}-{month:02d}","item_id":item_id,
            "captured_at_utc":captured.isoformat(),"product_generated_at_utc":generated.isoformat(),
            "retrieved_at_utc":observed.isoformat(),"catalog_sha256":digest(catalog_raw),
            "crop_sha256":digest(raster_raw),"processing_baseline":item["properties"].get("s2:processing_baseline"),
            "platform":item["properties"].get("platform"),"measure":result}
    return {"month":f"{year:04d}-{month:02d}","quality":"no_valid_scene",
            "catalog_sha256":digest(catalog_raw),"retrieved_at_utc":now.isoformat()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", required=True, help="First month YYYY-MM")
    parser.add_argument("--end", required=True, help="Last month YYYY-MM")
    args=parser.parse_args()
    start=datetime.strptime(args.start,"%Y-%m");end=datetime.strptime(args.end,"%Y-%m")
    if start>end or (end.year-start.year)*12+end.month-start.month>36:
        parser.error("The interval must be ordered and no longer than 37 months")
    now=datetime.now(timezone.utc)
    if (end.year,end.month)>=(now.year,now.month):
        parser.error("Only completed calendar months may be studied")
    months=[];year,month=start.year,start.month
    while (year,month)<=(end.year,end.month):
        row=collect_month(year,month);months.append(row)
        print(json.dumps({"month":row["month"],"result":row.get("quality",row.get("measure",{}).get("quality"))}),file=__import__('sys').stderr,flush=True)
        year,month=(year+1,1) if month==12 else (year,month+1)
    print(json.dumps({"schema":"idealab_sentinel_port_research_v1","source":"Copernicus Sentinel-2 L2A via Microsoft Planetary Computer",
        "bbox":BBOX,"grid":[WIDTH,HEIGHT],"roi_pixels":ROI,"months":months,
        "historical_availability_verified":False,"container_count":None,"trading_signal":None,"paper_ready":False,
        "limitations":["Exploratory colour statistic, not validated container occupancy or throughput.",
                       "Historical catalog generation is not proof of actual past availability.",
                       "A small fixed part of one terminal does not represent a company or the port."]},indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
