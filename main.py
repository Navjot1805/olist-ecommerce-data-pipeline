import argparse

from Extract.extract import DataExtractor
from Transform.transformer import DataTransformer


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

    extractor = DataExtractor(
        source_dir=r"D:\Olist-Data-Warehouse\ETL_Pipeline\Extract\raw",
        bronze_dir=r"D:\Olist-Data-Warehouse\ETL_Pipeline\Bronze"
    )

    transformer = DataTransformer(
        bronze_dir=r"D:\Olist-Data-Warehouse\ETL_Pipeline\Bronze",
        silver_dir=r"D:\Olist-Data-Warehouse\ETL_Pipeline\Silver"
    )

    # BRONZE LAYER
    if args.layer in ["bronze", "all"]:

        print("Starting Bronze Layer...")

        extractor.run_extraction()

        print("Bronze Layer Completed!")

    # SILVER LAYER
    if args.layer in ["silver", "all"]:

        print("Starting Silver Layer...")

        transformer.run_transformations()

        print("Silver Layer Completed!")


if __name__ == "__main__":
    main()