import pandas as pd
import logging

from pathlib import Path

from .products import transform_products
from .sellers import transform_sellers
from .category_translation import transform_category_translation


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
            print("Duplicate rows:", profile["duplicate_rows"])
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

        # --------------------------------------
        # STEP 1: LOAD BRONZE DATASETS
        # --------------------------------------

        print("\nLoading Bronze datasets...")

        products = self.load_bronze(
            "olist_products_dataset.parquet"
        )

        sellers = self.load_bronze(
            "olist_sellers_dataset.parquet"
        )

        translations = self.load_bronze(
            "product_category_name_translation.parquet"
        )

        print("\nBronze datasets loaded successfully!")

        # --------------------------------------
        # STEP 2: TRANSFORM PRODUCTS
        # --------------------------------------

        print("\nTransforming Products...")

        silver_products = transform_products(
            products
        )

        print("Products transformation completed!")

        # --------------------------------------
        # STEP 3: TRANSFORM SELLERS
        # --------------------------------------

        print("\nTransforming Sellers...")

        silver_sellers = transform_sellers(
            sellers
        )

        print("Sellers transformation completed!")

        # --------------------------------------
        # STEP 4: TRANSFORM CATEGORY TRANSLATION
        # --------------------------------------

        print("\nTransforming Category Translation...")

        silver_translations = transform_category_translation(
            translations,
            silver_products
        )

        print("Category Translation completed!")

        # --------------------------------------
        # STEP 5: SAVE SILVER DATASETS
        # --------------------------------------

        print("\nSaving Silver datasets...")

        self.save_silver(
            silver_products,
            "olist_products_dataset.parquet"
        )

        self.save_silver(
            silver_sellers,
            "olist_sellers_dataset.parquet"
        )

        self.save_silver(
            silver_translations,
            "product_category_name_translation.parquet"
        )

        # --------------------------------------
        # STEP 6: PIPELINE SUMMARY
        # --------------------------------------

        print("\n======================================")
        print("SILVER PIPELINE SUMMARY")
        print("======================================")

        print(
            f"Products: {len(silver_products)} rows"
        )

        print(
            f"Sellers: {len(silver_sellers)} rows"
        )

        print(
            f"Categories: {len(silver_translations)} rows"
        )

        print("\nSilver Layer completed successfully!")