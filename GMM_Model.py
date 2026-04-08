from sklearn.mixture import GaussianMixture
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import silhouette_score

df = pd.read_csv("UP_ground_water_Data_Cleaned.csv")

# Select only scaled mean features
# feature_cols = [c for c in df.columns if c.endswith("_mean_scaled")]

# X = df[feature_cols].values

toxic_features = [
    "As (ppb)_mean_scaled",
    "U (ppb)_mean_scaled",
    "F (mg/L)_mean_scaled",
    "Fe (ppm)_mean_scaled",
    "pH_mean_scaled"
    # add NO3_mean_scaled if present
]

X_toxic = df[toxic_features].values

print("GMM Feature Matrix Shape:", X_toxic.shape)
print("Number of features:", len(toxic_features))

gmm = GaussianMixture(
    n_components=3,
    covariance_type="full",
    random_state=42
)

gmm.fit(X_toxic)

clusters = gmm.predict(X_toxic)
cluster_probs = gmm.predict_proba(X_toxic)

results = df[["District"]].copy()

results["Cluster"] = clusters

for i in range(3):
    results[f"Prob_Cluster_{i}"] = cluster_probs[:, i]

results.head()

sil_score = silhouette_score(X_toxic, clusters)
print("Silhouette Score:", sil_score)

cluster_profile = (
    df
    .assign(Cluster=clusters)
    .groupby("Cluster")[toxic_features]
    .mean()
)

cluster_profile

zone_map = {
    0: "Low",
    1: "Medium",
    2: "Hot"
}

results["Water_Risk_Zone"] = results["Cluster"].map(zone_map)

final_df = df.merge(results, on="District")
final_df.to_csv("UP_groundwater_2023_GMM_Clusters.csv", index=False)

print(df[toxic_features].var().sort_values(ascending=False))

df_results = pd.read_csv("UP_groundwater_2023_GMM_Clusters.csv")
print(df_results["Water_Risk_Zone"].value_counts())
