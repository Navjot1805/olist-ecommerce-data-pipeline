from .common import(
    validate_primary_key,
    standardize_strings,
    convert_dates
)
import pandas as pd

def transform_products(df):
    df = df.copy()

    # validate product ID's
    df = validate_primary_key(
        df,
        "product_id"
    )

    # Standardize category names
    df = standardize_strings(
        df,
        ["product_category_name"]
    )

    df["product_category_name"] = (
        df["product_category_name"]
        .str.lower()
    )

    # 3. Preserve missing categories
    # No fillna() because missing categories are allowed.

    # validate physical measurements
    measurements_columns = [
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm"
    ]

    for col in measurements_columns:
        if (df[col]<0).any():
            raise ValueError(f"Negative Values found in {col}")


    # 5. Preserve missing measurements
    # No dropna() or fillna().

    # 6. Validate remaining numeric attributes
    numeric_columns = [
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty"
    ]

    for col in numeric_columns:

        if (df[col] < 0).any():
            raise ValueError(
                f"Negative values found in {col}"
            )

    return df  

    