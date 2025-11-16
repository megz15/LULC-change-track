# Author: Meghraj Goswami
# Shapefiles sourced from FAO GAUL dataset
# and converted to geojson using https://mygeodata.cloud/

import ee
import json

ee.Initialize(project="ee-ww-1")

LULC_CLASSES = [
    # 'water',
    'trees',
    # 'grass',
    # 'flooded_vegetation',
    'crops',
    'shrub_and_scrub',
    'built',
    # 'bare',
    # 'snow_and_ice'
]

def load_geojson_feature_collection(fp):
    with open(fp) as f:
        gj = json.load(f)
    return ee.FeatureCollection(gj)

def lulc_area_dynamic_world(region, year):
    geometry = region.geometry()

    dw = ee.ImageCollection("GOOGLE/DYNAMICWORLD/V1") \
            .filterDate(f"{year}-01-01", f"{year}-12-31") \
            .filterBounds(geometry)

    mean_img = dw.select(LULC_CLASSES).mean()
    pixel_area = ee.Image.pixelArea()  # in m²

    results = {}

    for band in LULC_CLASSES:
        area_img = mean_img.select(band).multiply(pixel_area)

        area_m2 = area_img.reduceRegion(
            reducer=ee.Reducer.sum(),
            geometry=geometry,
            scale=10,
            maxPixels=5e12
        ).get(band)

        print("Calculated area image for band:", band)

        results[band] = (area_m2.getInfo() or 0) / 1e6  # km²

    return results

delhi_fc = load_geojson_feature_collection("geojson/delhi.geojson")
hyd_fc = load_geojson_feature_collection("geojson/hyd.geojson")
bastar_fc = load_geojson_feature_collection("geojson/bastar.geojson")

years = list(range(2016, 2025))

for year in years:
    print(f"Year: {year}")

    delhi_areas = lulc_area_dynamic_world(delhi_fc, year)
    print("Delhi LULC Areas (km²):", delhi_areas)

    hyd_areas = lulc_area_dynamic_world(hyd_fc, year)
    print("Hyderabad LULC Areas (km²):", hyd_areas)

    bastar_areas = lulc_area_dynamic_world(bastar_fc, year)
    print("Bastar LULC Areas (km²):", bastar_areas)