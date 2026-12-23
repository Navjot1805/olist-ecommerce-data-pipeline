import argparse

from pathlib import Path

from Extract.extract import DataExtractor
from Transform.transformer import DataTransformer


# ==========================================
# PROJECT PATH CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

RAW_DIR = BASE_DIR / "Extract" / "raw"
BRONZE_DIR = BASE_DIR / "Bronze"
SILVER_DIR = BASE_DIR / "Silver"


# ==========================================
# MAIN ETL PIPELINE
# ==========================================

def main():

    parser = argparse.ArgumentParser(
        description="Olist Data Warehouse ETL Pipeline"
    )

    parser.add_argument(
        "--layer",
        choices=["bronze", "silver", "all"],
        required=True,
        help="Choose which ETL layer to execute"
    )

    args = parser.parse_args()

    print("\n======================================")
    print("OLIST DATA WAREHOUSE ETL PIPELINE")
    print("======================================")

    # ======================================
    # BRONZE LAYER
    # ======================================

    if args.layer in ["bronze", "all"]:

        print("\nStarting Bronze Layer...")

        extractor = DataExtractor(
            source_dir=RAW_DIR,
            bronze_dir=BRONZE_DIR
        )

        extractor.run_extraction()

        print("\nBronze Layer Completed!")

    # ======================================
    # SILVER LAYER
    # ======================================

    if args.layer in ["silver", "all"]:

        print("\nStarting Silver Layer...")

        transformer = DataTransformer(
            bronze_dir=BRONZE_DIR,
            silver_dir=SILVER_DIR
        )

        transformer.run_transformations()

        print("\nSilver Layer Completed!")

    # ======================================
    # PIPELINE COMPLETION
    # ======================================

    print("\n======================================")
    print("ETL EXECUTION FINISHED SUCCESSFULLY")
    print("======================================")


if __name__ == "__main__":
    main()