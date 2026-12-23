from .common import (
    standardize_strings,
    validate_primary_key
)

def transform_customer(df):
    df = df.copy()

    #standardize text
    df = standardize_strings(
        df,
        [
            "customer_id",
            "customer_unique_id",
            "customer_city",
            "customer_state"
        ]
    )

    # standardize location
    df["customer_city"] = (
        df["customer_city"].str.lower()
    )
    df["customer_state"] = (
        df["customer_state"].str.upper()
    )
    df = validate_primary_key(
        df,
        "customer_id"
    )

    return df