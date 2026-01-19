import os
import yaml
import pandas as pd
import geopandas as gpd
import osmnx as ox
import h3


def shapely_to_latlngpoly(geom):
    """
    Convert shapely Polygon / MultiPolygon to h3.LatLngPoly.
    H3 expects coordinates in (lat, lon) order.
    """
    if geom.geom_type == "Polygon":
        exterior = [(y, x) for x, y in geom.exterior.coords]  # (lat, lon)

        holes = []
        for interior in geom.interiors:
            holes.append([(y, x) for x, y in interior.coords])

        return h3.LatLngPoly(exterior, *holes)

    elif geom.geom_type == "MultiPolygon":
        # Merge multipolygon into one polygon (best approximation)
        largest_poly = max(list(geom.geoms), key=lambda p: p.area)
        return shapely_to_latlngpoly(largest_poly)

    else:
        raise ValueError(f"Unsupported geometry type: {geom.geom_type}")


def main():
    os.makedirs("data/processed", exist_ok=True)

    config = yaml.safe_load(open("configs/kolkata.yaml"))
    city = config["city_name"]
    res = config["h3_resolution"]

    print(f"Fetching boundary for: {city}")
    boundary = ox.geocode_to_gdf(city)
    geom = boundary.geometry.iloc[0]

    poly = shapely_to_latlngpoly(geom)

    print("Generating H3 cells...")
    cells = list(h3.polygon_to_cells(poly, res))

    rows = []
    for c in cells:
        lat, lon = h3.cell_to_latlng(c)
        rows.append({"h3": c, "lat": lat, "lon": lon})

    df = pd.DataFrame(rows)
    df.to_csv("data/processed/kolkata_h3_grid.csv", index=False)

    print(f"✅ Generated {len(df)} H3 cells at resolution {res}")
    print("✅ Saved: data/processed/kolkata_h3_grid.csv")


if __name__ == "__main__":
    main()
