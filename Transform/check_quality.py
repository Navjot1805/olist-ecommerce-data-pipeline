import pandas as pd

# Load Silver Geolocation dataset
df = pd.read_parquet(
    "Silver/olist_geolocation_dataset.parquet"
)

# Count invalid coordinates
invalid_count = df["invalid_coordinates"].sum()

print("Total Rows:", len(df))
print("Invalid Coordinates:", invalid_count)

# Display invalid records
print(
    df[df["invalid_coordinates"]]
    .head(10)
)