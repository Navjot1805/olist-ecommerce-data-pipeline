import pandas as pd
def build_dim_customers(customers):
    df = customers.copy()

    df = df.drop_duplicates(
        subset = ["customer_id"]
    )

    df = df.sort_values(
        "customer_id"
    ).reset_index(drop=True)

    df.insert(
        0,
        "customer_key",
        range(1,len(df) +1)
    )

    return df

def build_dim_products(products, translations):
    df = products.copy()

    df = df.merge(
        translations,
        on="product_category_name",
        how="left",
        validate="many_to_one"
    )

    df = df.drop_duplicates(
        subset=["product_id"]
    )

    df = df.sort_values(
        "product_id"
    ).reset_index(drop=True)

    df.insert(
        0,
        "product_key",
        range(1,len(df) + 1)
    )

    return df

def build_dim_seller(sellers):
    df = sellers.copy()

    df = df.drop_duplicates(
        subset=["seller_id"]
    )
    df = df.sort_values(
        "seller_id"
    ).reset_index(drop=True)

    df.insert(
        0,
        "seller_key",
        range(1, len(df) + 1)
    )
    return df

def build_dim_date(orders):

    start_date = orders[
        "order_purchase_timestamp"
    ].min().normalize()

    end_date = orders[
        "order_estimated_delivery_date"
    ].max().normalize()

    dates = pd.date_range(
        start=start_date,
        end=end_date,
        freq="D"
    )

    df = pd.DataFrame({
        "full_date": dates
    })

    df["date_key"] = (
        df["full_date"].dt.strftime("%Y%m%d")
        .astype(int)
    )

    df["year"] = df["full_date"].dt.year
    df["quarter"] = df["full_date"].dt.quarter
    df["month"] = df["full_date"].dt.month
    df["month_name"] = df["full_date"].dt.month_name()
    df["day"] = df["full_date"].dt.day
    df["day_of_week"] = df["full_date"].dt.dayofweek

    return df[
        [
            "date_key",
            "full_date",
            "year",
            "quarter",
            "month",
            "month_name",
            "day",
            "day_of_week"
        ]
    ]

def build_dim_payment_type(payments):

    df = payments[["payment_type"]].copy()

    df = (
        df.drop_duplicates()
        .sort_values("payment_type")
        .reset_index(drop=True)
    )

    df.insert(
        0,
        "payment_type_key",
        range(1, len(df) + 1)
    )

    return df


def build_dim_order_status(orders):

    df = orders[["order_status"]].copy()

    # Get unique order statuses
    df = (
        df.drop_duplicates()
        .sort_values("order_status")
        .reset_index(drop=True)
    )

    # Generate surrogate key
    df.insert(
        0,
        "order_status_key",
        range(1, len(df) + 1)
    )

    return df