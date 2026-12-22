from .common import (
    convert_dates,
    standardize_strings,
    validate_primary_key
)

def transform_orders(df):
    df = df.copy()

    # Standardize ID's and other status

    df = standardize_strings(
        df,
        [
            "order_id",
            "customer_id",
            "order_status"
        ]
    )

    df["order_status"] = (
        df["order_status"].str.lower()
    )

    #Convert date columns
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delievered_customer_date",
        "order_delievered_carrier_date",
        "order_estimated_delievery_date"
    ]

    df = convert_dates(
        df,
        date_columns
    )

    # validate primary keys

    df = validate_primary_key(
        df,
        "order_id"
    )

    if df["order_purchase_timestamp"].isna().any():
        raise ValueError(
            "Invalid or missing purchase timestamps"
        )

    df["invalid_delievery_sequence"] = (
        df["order_delievered_customer_rate"].notna()
        &
        (df["order_delievered_customer_date"]
        <
        df["order_purchase_timestamp"]
        )
    )
    