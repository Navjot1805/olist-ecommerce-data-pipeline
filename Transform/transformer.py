import pandas as pd
import logging

from pathlib import Path

# ==========================================
# IMPORT TRANSFORMATION FUNCTIONS
# ==========================================

from .customers import transform_customer
from .geolocation import transform_geolocation
from .orders import transform_orders
from .order_item import transform_order_item
from .order_payments import transform_order_payment
from .reviews import transform_reviews

from .products import transform_products
from .sellers import transform_sellers
from .category_translation import transform_category_translation

# Data validation
from .data_validations import validate_foreign_key


class DataTransformer:

    def __init__(self, bronze_dir, silver_dir):

        self.bronze_dir = Path(bronze_dir)
        self.silver_dir = Path(silver_dir)

        # Create Silver directory
        self.silver_dir.mkdir(
            exist_ok=True,
            parents=True
        )

    # ==========================================
    # STEP 1: LOAD BRONZE DATA
    # ==========================================

    def load_bronze(self, file_name):

        file_path = self.bronze_dir / file_name

        if not file_path.exists():
            raise FileNotFoundError(
                f"Bronze file not found: {file_path}"
            )

        df = pd.read_parquet(file_path)

        print(f"Loaded: {file_name}")

        return df

    # ==========================================
    # STEP 2: DISCOVER BRONZE FILES
    # ==========================================

    def get_bronze_files(self):

        files = sorted(
            self.bronze_dir.glob("*.parquet")
        )

        if not files:
            raise FileNotFoundError(
                "No Parquet files found in Bronze!"
            )

        return files

    # ==========================================
    # STEP 3: PROFILE DATA
    # ==========================================

    def profile_data(self, df):

        profile = {
            "total_rows": df.shape[0],

            "total_columns": df.shape[1],

            "missing_values": df.isnull().sum(),

            "duplicate_rows": df.duplicated().sum(),

            "data_types": df.dtypes,

            "memory_usage_mb": round(
                df.memory_usage(deep=True).sum()
                / (1024 * 1024),
                2
            )
        }

        return profile

    # ==========================================
    # STEP 4: PROFILE ALL BRONZE FILES
    # ==========================================

    def profile_all_files(self):

        files = self.get_bronze_files()

        for file_path in files:

            print(f"\nProcessing: {file_path.name}")

            df = self.load_bronze(file_path.name)

            profile = self.profile_data(df)

            print("Rows:", profile["total_rows"])

            print("Columns:", profile["total_columns"])

            print(
                "Duplicate rows:",
                profile["duplicate_rows"]
            )

            print(
                "Memory Usage (MB):",
                profile["memory_usage_mb"]
            )

            print("\nMissing Values:")
            print(profile["missing_values"])

            print("\nData Types:")
            print(profile["data_types"])

            print("-" * 60)

    # ==========================================
    # STEP 5: SAVE SILVER DATA
    # ==========================================

    def save_silver(self, df, file_name):

        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                f"Cannot save invalid DataFrame: {file_name}"
            )

        output_path = self.silver_dir / file_name

        df.to_parquet(
            output_path,
            index=False
        )

        print(f"Saved: {output_path}")

        return output_path

    # ==========================================
    # STEP 6: RUN BRONZE TO SILVER PIPELINE
    # ==========================================

    def run_transformations(self):

        print("\n======================================")
        print("STARTING BRONZE TO SILVER PIPELINE")
        print("======================================")

        # ======================================
        # 1. DATASET CONFIGURATION
        # ======================================

        datasets = {
            "customers": "olist_customers_dataset.parquet",
            "geolocation": "olist_geolocation_dataset.parquet",
            "orders": "olist_orders_dataset.parquet",
            "order_items": "olist_order_items_dataset.parquet",
            "payments": "olist_order_payments_dataset.parquet",
            "reviews": "olist_order_reviews_dataset.parquet",
            "products": "olist_products_dataset.parquet",
            "sellers": "olist_sellers_dataset.parquet",
            "translations": "product_category_name_translation.parquet"
        }

        # ======================================
        # 2. LOAD ALL BRONZE DATASETS
        # ======================================

        print("\nLoading Bronze datasets...")

        bronze = {}

        for name, filename in datasets.items():

            bronze[name] = self.load_bronze(
                filename
            )

        print("\nAll Bronze datasets loaded!")

        # ======================================
        # 3. APPLY SILVER TRANSFORMATIONS
        # ======================================

        print("\nStarting Silver transformations...")

        silver = {}

        # CUSTOMERS
        print("\nTransforming Customers...")

        silver["customers"] = transform_customer(
            bronze["customers"]
        )

        # GEOLOCATION
        print("\nTransforming Geolocation...")

        silver["geolocation"] = transform_geolocation(
            bronze["geolocation"]
        )

        # ORDERS
        print("\nTransforming Orders...")

        silver["orders"] = transform_orders(
            bronze["orders"]
        )

        # PRODUCTS
        print("\nTransforming Products...")

        silver["products"] = transform_products(
            bronze["products"]
        )

        # SELLERS
        print("\nTransforming Sellers...")

        silver["sellers"] = transform_sellers(
            bronze["sellers"]
        )

        # Validate required parent tables before using them
        for name in ["products", "sellers"]:

            if not isinstance(silver[name], pd.DataFrame):
                raise TypeError(
                    f"Transformation did not return a DataFrame: {name}"
                )

        # ORDER ITEMS
        print("\nTransforming Order Items...")

        silver["order_items"] = transform_order_item(
            bronze["order_items"],
            silver["products"],
            silver["sellers"]
        )

        # PAYMENTS
        print("\nTransforming Payments...")

        silver["payments"] = transform_order_payment(
            bronze["payments"]
        )

        # REVIEWS
        print("\nTransforming Reviews...")

        silver["reviews"] = transform_reviews(
            bronze["reviews"]
        )

        # CATEGORY TRANSLATION
        print("\nTransforming Category Translation...")

        silver["translations"] = transform_category_translation(
            bronze["translations"],
            silver["products"]
        )

        print("\nAll Silver transformations completed!")

        # ======================================
        # 4. VALIDATE TRANSFORMATION OUTPUTS
        # ======================================

        print("\nValidating transformation outputs...")

        for name, df in silver.items():

            if not isinstance(df, pd.DataFrame):
                raise TypeError(
                    f"Transformation did not return a DataFrame: {name}"
                )

            print(
                f"{name}: {len(df)} rows"
            )

        print("\nTransformation output validation passed!")

        # ======================================
        # 5. FOREIGN KEY VALIDATION
        # ======================================

        print("\nStarting Foreign Key Validation...")

        relationships = [
            ("orders", "customers", "customer_id", "customer_id"),

            ("order_items", "orders", "order_id", "order_id"),

            ("order_items", "products", "product_id", "product_id"),

            ("order_items", "sellers", "seller_id", "seller_id"),

            ("payments", "orders", "order_id", "order_id"),

            ("reviews", "orders", "order_id", "order_id")
        ]

        for child, parent, foreign_key, primary_key in relationships:

            print(
                f"\nValidating {child} -> {parent}"
            )

            validate_foreign_key(
                silver[child],
                silver[parent],
                foreign_key,
                primary_key
            )

        print("\nForeign Key Validation Completed!")

        # ======================================
        # 6. SILVER DATA QUALITY REPORT
        # ======================================

        print("\n======================================")
        print("SILVER DATA QUALITY REPORT")
        print("======================================")

        for name, df in silver.items():

            print(f"\nDataset: {name}")

            print(
                "Bronze Rows:",
                len(bronze[name])
            )

            print(
                "Silver Rows:",
                len(df)
            )

            print(
                "Silver Columns:",
                len(df.columns)
            )

            print(
                "Duplicate Rows:",
                df.duplicated().sum()
            )

            print("\nMissing Values:")
            print(df.isna().sum().to_string())

            print("\nData Types:")
            print(df.dtypes.to_string())

            print("-" * 60)

        # ======================================
        # 7. SAVE ALL SILVER DATASETS
        # ======================================

        print("\nSaving Silver datasets...")

        for name, filename in datasets.items():

            self.save_silver(
                silver[name],
                filename
            )

        # ======================================
        # 8. PIPELINE SUMMARY
        # ======================================

        print("\n======================================")
        print("SILVER PIPELINE COMPLETED")
        print("======================================")

        print(f"Total datasets processed: {len(silver)}")

        total_bronze_rows = sum(
            len(df) for df in bronze.values()
        )

        total_silver_rows = sum(
            len(df) for df in silver.values()
        )

        print(
            f"Total Bronze Rows: {total_bronze_rows}"
        )

        print(
            f"Total Silver Rows: {total_silver_rows}"
        )

        print("\nAll Silver datasets saved successfully!")

        return silver