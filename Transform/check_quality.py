import pandas as pd
from pathlib import Path

# Get ETL_pipeline directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load Silver Geolocation
df = pd.read_parquet(
    BASE_DIR / "Silver" / "olist_geolocation_dataset.parquet"
)

# Count invalid coordinates
invalid_count = df["invalid_coordinates"].sum()

print("Total Rows:", len(df))
print("Invalid Coordinates:", invalid_count)

# Display invalid records
print(
    df[df["invalid_coordinates"]].head(10)
)

# Load Silver Orders
orders = pd.read_parquet(
    BASE_DIR / "Silver" / "olist_orders_dataset.parquet"
)

# Count invalid delivery sequences
invalid_orders = orders[
    orders["invalid_delivery_sequence"]
]

print("\nTotal Orders:", len(orders))
print("Invalid Delivery Sequences:", len(invalid_orders))

# Display invalid orders
print(invalid_orders.head(10))