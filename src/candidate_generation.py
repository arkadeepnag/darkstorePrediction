import os
import yaml
import pandas as pd


def main():
    os.makedirs("data/processed", exist_ok=True)

    config = yaml.safe_load(open("configs/kolkata.yaml"))
    top_n = config["top_candidate_cells"]

    df = pd.read_csv("data/processed/kolkata_h3_features.csv")

    df = df[df["demand_score"] > 0].copy()
    df = df.sort_values("demand_score", ascending=False).head(top_n)

    df.to_csv("data/processed/candidates.csv", index=False)

    print(f"✅ Candidates saved: {len(df)} rows → data/processed/candidates.csv")


if __name__ == "__main__":
    main()
