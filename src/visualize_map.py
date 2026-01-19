import pandas as pd
import folium
from folium.plugins import HeatMap


def main():
    features = pd.read_csv("data/processed/kolkata_h3_features.csv")
    stores = pd.read_csv("data/outputs/recommended_stores.csv")

    m = folium.Map(location=[22.5726, 88.3639], zoom_start=11)

    # Heatmap of demand
    heat_data = [
        [r["lat"], r["lon"], r["demand_score"]]
        for _, r in features.iterrows()
        if r["demand_score"] > 0
    ]

    if heat_data:
        HeatMap(heat_data, radius=10, blur=15, max_zoom=13).add_to(m)

    # Store markers
    for _, r in stores.iterrows():
        folium.CircleMarker(
            location=[r["lat"], r["lon"]],
            radius=7,
            popup=f"Store H3: {r['h3']} | Gain: {r['gain']:.2f}",
            fill=True,
        ).add_to(m)

    m.save("data/outputs/kolkata_darkstores_map.html")
    print("✅ Map saved: data/outputs/kolkata_darkstores_map.html")


if __name__ == "__main__":
    main()
