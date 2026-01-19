import os
import pandas as pd
import yaml
from math import radians, cos, sin, asin, sqrt


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = (
        sin(dlat / 2) ** 2
        + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    )
    return 2 * R * asin(sqrt(a))


def main():
    os.makedirs("data/outputs", exist_ok=True)

    config = yaml.safe_load(open("configs/kolkata.yaml"))
    K = config["num_stores"]
    sla = config["sla_minutes"]

    # 30 mins travel radius approximation
    avg_speed_kmph = config["speed_kmph"].get("default", 18)
    radius_km = (avg_speed_kmph * sla) / 60.0

    grid = pd.read_csv("data/processed/kolkata_h3_features.csv")
    candidates = pd.read_csv("data/processed/candidates.csv")

    # dictionary for speed
    demand_map = grid.set_index("h3")["demand_score"].to_dict()
    lat_map = grid.set_index("h3")["lat"].to_dict()
    lon_map = grid.set_index("h3")["lon"].to_dict()

    uncovered = set(grid["h3"].tolist())
    selected = []
    used_candidates = set()

    def covered_cells(clat, clon):
        cov = []
        for h in uncovered:
            d = haversine_km(clat, clon, lat_map[h], lon_map[h])
            if d <= radius_km:
                cov.append(h)
        return cov

    for i in range(K):
        best_row = None
        best_gain = -1
        best_cov = None

        for _, c in candidates.iterrows():
            if c["h3"] in used_candidates:
                continue

            cov = covered_cells(c["lat"], c["lon"])

            gain = sum(demand_map[h] for h in cov)

            # even if gain=0, allow picking something (to always get 20 stores)
            if gain > best_gain:
                best_gain = gain
                best_row = c
                best_cov = cov

        if best_row is None:
            break

        used_candidates.add(best_row["h3"])
        selected.append(
            {
                "h3": best_row["h3"],
                "lat": best_row["lat"],
                "lon": best_row["lon"],
                "gain": best_gain,
            }
        )

        # mark covered
        for h in best_cov:
            uncovered.discard(h)

        print(
            f"[{i+1}/{K}] picked {best_row['h3']} gain={best_gain:.2f} uncovered={len(uncovered)}"
        )

    out = pd.DataFrame(selected)
    out.to_csv("data/outputs/recommended_stores.csv", index=False)

    print("✅ Saved: data/outputs/recommended_stores.csv")
    print(out.head())


if __name__ == "__main__":
    main()
