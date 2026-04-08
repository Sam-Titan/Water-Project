import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("UP_groundwater_2023_GMM_Clusters.csv")

toxic_features = [
    "U (ppb)_mean_scaled",
    "As (ppb)_mean_scaled",
    "F (mg/L)_mean_scaled",
    "Fe (ppm)_mean_scaled",
    "pH_mean_scaled"
]

for col in toxic_features:
    plt.figure()
    
    data = [
        df[df["Water_Risk_Zone"] == "Low"][col],
        df[df["Water_Risk_Zone"] == "Medium"][col],
        df[df["Water_Risk_Zone"] == "Hot"][col]
    ]
    
    plt.boxplot(data, labels=["Low", "Medium", "Hot"])
    plt.title(f"{col} distribution across risk zones")
    plt.ylabel("Scaled Value (0–1)")
    plt.xlabel("Water Risk Zone")
    plt.grid(True)
    
    plt.show()

plt.figure()

for zone in ["Low", "Medium", "Hot"]:
    subset = df[df["Water_Risk_Zone"] == zone]
    plt.scatter(
        subset["Longitude_mean"],
        subset["Latitude_mean"],
        label=zone,
        alpha=0.7
    )

plt.xlabel("Longitude")
plt.ylabel("Latitude")
plt.title("Spatial Distribution of Groundwater Toxicity Zones (UP)")
plt.legend()
plt.grid(True)

plt.show()
