import os
import osmnx as ox

CITY = "Kolkata, India"


def main():
    os.makedirs("data/raw", exist_ok=True)

    print("Downloading road network for Kolkata...")
    G = ox.graph_from_place(CITY, network_type="drive")
    ox.save_graphml(G, "data/raw/kolkata_roads.graphml")

    print("Downloading POIs (shops, amenities, buildings)...")
    tags = {
        "shop": True,
        "amenity": ["restaurant", "fast_food", "cafe"],
        "building": True,
    }

    pois = ox.features_from_place(CITY, tags)
    pois.to_file("data/raw/kolkata_pois.geojson", driver="GeoJSON")

    print("✅ Saved:")
    print(" - data/raw/kolkata_roads.graphml")
    print(" - data/raw/kolkata_pois.geojson")


if __name__ == "__main__":
    main()
