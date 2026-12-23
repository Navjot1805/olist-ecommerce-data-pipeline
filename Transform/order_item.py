from .common import (
    standardize_strings,
    validate_primary_key,
    remove_duplicates,
    convert_dates
)



def transform_order_item(df,products,sellers):
    df = df.copy()

    # Convert shipping_limit_date to datetime.
    df = convert_dates(
        df,
        ["shipping_limit_date"]
    )
    
    # Validate uniqueness of (order_id, order_item_id).
    df = validate_primary_key(
        df,
        ["order_id",
        "order_item_id"]
    )

    # Validate price
    if (df["price"] < 0).any():
        raise ValueError("Negative prices found!")

    # Validate freight value
    if (df["freight_value"] < 0).any():
        raise ValueError("Negative freight values found!")

    # Check that product_id and seller_id exist in their respective tables.
    invalid_products = df[
        df["product_id"].isna()
        | ~df["product_id"].isin(
            products["product_id"]
        )
    ]
    invalid_sellers = df[
        df["seller_id"].isna()
        | ~df["seller_id"].isin(
            sellers["seller_id"]
        )
    ]

    print("Invalid Products:", len(invalid_products))
    print("Invalid Sellers:", len(invalid_sellers))

    if not invalid_products.empty:
        raise ValueError(
            f"{len(invalid_products)} invalid product references"
        )

    if not invalid_sellers.empty:
        raise ValueError(
            f"{len(invalid_sellers)} invalid seller references"
        )

    return df











