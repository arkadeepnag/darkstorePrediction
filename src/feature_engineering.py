import pandas as pd
import geopandas as gpd
import h3
from shapely.geometry import Point


def h3_of_point(lat, lon, res):
    return h3.latlng_to_cell(lat, lon, res)


def main():
    grid = pd.read_csv("data/processed/kolkata_h3_grid.csv")
    pois = gpd.read_file("data/raw/kolkata_pois.geojson")

    # Keep only point-like geometries
    pois = pois[pois.geometry.type.isin(["Point"])].copy()

    # Config
    RES = 8

    def tag_count(df, col, value=None):
        if col not in df.columns:
            return pd.Series(dtype=int)
        if value is None:
            return df[col].notna()
        return df[col] == value

    # Assign each POI to H3
    pois["lat"] = pois.geometry.y
    pois["lon"] = pois.geometry.x
    pois["h3"] = pois.apply(lambda r: h3_of_point(r["lat"], r["lon"], RES), axis=1)

    # Basic feature counts
    features = pois.groupby("h3").agg(poi_count=("h3", "count"))

    # Restaurants + food demand proxy
    if "amenity" in pois.columns:
        food = pois[pois["amenity"].isin(["restaurant", "fast_food", "cafe"])]
        food_counts = food.groupby("h3").size().rename("food_pois")
        features = features.join(food_counts, how="left")

    # Shops proxy
    if "shop" in pois.columns:
        shop_counts = (
            pois[pois["shop"].notna()].groupby("h3").size().rename("shop_pois")
        )
        features = features.join(shop_counts, how="left")

    features = features.fillna(0).reset_index()

    # Merge with grid
    out = grid.merge(features, on="h3", how="left").fillna(0)

    # Demand score (simple weighted model)
    out["demand_score"] = (
        1.0 * out["poi_count"] + 2.0 * out["food_pois"] + 1.5 * out["shop_pois"]
    )

    out.to_csv("data/processed/kolkata_h3_features.csv", index=False)
    print("Saved features + demand score")


if __name__ == "__main__":
    main()
