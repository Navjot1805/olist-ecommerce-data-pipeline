import pandas as pd

from .common import (
    validate_primary_key,
    standardize_strings
)


def transform_category_translation(df, products):

    df = df.copy()

    # 1. Standardize string columns
    df = standardize_strings(
        df,
        [
            "product_category_name",
            "product_category_name_english"
        ]
    )

    df["product_category_name"] = (
        df["product_category_name"]
        .str.lower()
    )

    df["product_category_name_english"] = (
        df["product_category_name_english"]
        .str.lower()
    )

    # 2. Catch empty category names
    required_columns = [
        "product_category_name",
        "product_category_name_english"
    ]

    for col in required_columns:

        invalid = df[col].isna() | df[col].eq("")

        if invalid.any():
            raise ValueError(
                f"Missing or blank values in {col}"
            )

    # 3. Validate unique source categories
    df = validate_primary_key(
        df,
        "product_category_name"
    )

    # 4. Check categories without translations
    product_categories = (
        products["product_category_name"]
        .dropna()
        .loc[lambda s: s.ne("")]
        .unique()
    )

    missing_translations = [
        category
        for category in product_categories
        if category not in set(df["product_category_name"])
    ]

    print(
        "Categories without translations:",
        len(missing_translations)
    )

    if missing_translations:
        print("Missing translations:")
        print(missing_translations)

    return df