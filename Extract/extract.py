import pandas as pd
import logging

from pathlib import Path
from datetime import datetime


class DataExtractor:

    def __init__(self, source_dir, bronze_dir):

        self.source_dir = Path(source_dir)
        self.bronze_dir = Path(bronze_dir)

        self.bronze_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    # 1. Discover source files
    def discover_files(self):

        files = list(self.source_dir.glob("*.csv"))

        if not files:
            raise FileNotFoundError("No CSV files found!")

        return files

    # 2. Extract CSV
    def extract_csv(self, file_path):

        df = pd.read_csv(file_path)

        return df

    # 3. Collect metadata
    def collect_metadata(self, df, file_path):

        metadata = {
            "source_file": file_path.name,
            "rows": len(df),
            "columns": len(df.columns),
            "file_size_mb": round(
                file_path.stat().st_size / (1024 * 1024), 2
            ),
            "extracted_at": datetime.now()
        }

        return metadata

    # 4. Save to Bronze
    def save_to_bronze(self, df, file_name):

        output_path = self.bronze_dir / f"{file_name}.parquet"

        df.to_parquet(output_path, index=False)

        return output_path

    # 5. Run extraction
    def run_extraction(self):

        files = self.discover_files()

        for file_path in files:

            print(f"Extracting: {file_path.name}")

            df = self.extract_csv(file_path)

            metadata = self.collect_metadata(df, file_path)

            output_path = self.save_to_bronze(
                df,
                file_path.stem
            )

            print(metadata)
            print(f"Saved to: {output_path}")
            print("-" * 40)