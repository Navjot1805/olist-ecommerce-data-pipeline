import pandas as pd

from .common import (
    validate_primary_key,
    standardize_strings
)


def transform_sellers(df):

    df = df.copy()

    # 1. Validate seller ID
    df = validate_primary_key(
        df,
        "seller_id"
    )

    # 2. Standardize city and state
    df = standardize_strings(
        df,
        ["seller_city", "seller_state"]
    )

    df["seller_city"] = (
        df["seller_city"].str.lower()
    )

    df["seller_state"] = (
        df["seller_state"].str.upper()
    )

    # 3. Convert ZIP prefix to string
    df["seller_zip_code_prefix"] = (
        df["seller_zip_code_prefix"]
        .astype("string")
        .str.strip()
    )

    # 4. Restore five-digit ZIP-prefix format
    df["seller_zip_code_prefix"] = (
        df["seller_zip_code_prefix"]
        .str.zfill(5)
    )

    # 5. Validate ZIP-prefix formatting
    invalid_zip = (
        df["seller_zip_code_prefix"].isna()
        |
        ~df["seller_zip_code_prefix"].str.fullmatch(r"\d{5}").fillna(False)
    )

    if invalid_zip.any():
        raise ValueError(
            f"Invalid seller ZIP prefixes: {invalid_zip.sum()}"
        )

    return df