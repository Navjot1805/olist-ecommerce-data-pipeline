import pandas as pd


# =====================================================
# FACT ORDERS
# Grain: One row per order_id
# =====================================================

def build_fact_orders(orders, dim_customers,dim_order_status):

    df = orders.copy()

    # Attach customer surrogate key
    df = df.merge(
        dim_customers[["customer_id", "customer_key"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Attach order status surrogate key
    df = df.merge(
        dim_order_status[
            ["order_status", "order_status_key"]
            ],
            on="order_status",
            how="left",
            validate="many_to_one"
)

    # Validate customer references
    if df["customer_key"].isna().any():
        raise ValueError("Missing customer keys in fact_orders!")

    if df["order_status_key"].isna().any():
        raise ValueError(
        "Missing order status keys in fact_orders!"
    )

    # Purchase date key
    df["purchase_date_key"] = (
        df["order_purchase_timestamp"]
        .dt.strftime("%Y%m%d")
        .astype("Int64")
    )

    # Delivered date key
    df["delivered_date_key"] = (
        df["order_delivered_customer_date"]
        .dt.strftime("%Y%m%d")
        .astype("Int64")
    )

    # Delivery duration in days
    df["delivery_days"] = (
        df["order_delivered_customer_date"]
        - df["order_purchase_timestamp"]
    ).dt.total_seconds() / 86400

    # One row represents one order
    df["order_count"] = 1

    # Validate grain
    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate orders found!")

    if len(df) != len(orders):
        raise ValueError("Order row count changed!")

    return df[
        [
            "order_id",
            "customer_key",
            "purchase_date_key",
            "delivered_date_key",
            "order_status_key",
            "delivery_days",
            "order_count"
        ]
    ].copy()


# =====================================================
# FACT ORDER ITEMS
# Grain: One row per (order_id, order_item_id)
# =====================================================

def build_fact_order_items(
    order_items,
    orders,
    dim_products,
    dim_sellers,
    dim_customers
):

    df = order_items.copy()

    # Attach order information
    df = df.merge(
        orders[
            [
                "order_id",
                "customer_id",
                "order_purchase_timestamp"
            ]
        ],
        on="order_id",
        how="left",
        validate="many_to_one"
    )

    # Attach customer key
    df = df.merge(
        dim_customers[["customer_id", "customer_key"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Attach product key
    df = df.merge(
        dim_products[["product_id", "product_key"]],
        on="product_id",
        how="left",
        validate="many_to_one"
    )

    # Attach seller key
    df = df.merge(
        dim_sellers[["seller_id", "seller_key"]],
        on="seller_id",
        how="left",
        validate="many_to_one"
    )

    # Purchase date key
    df["purchase_date_key"] = (
        df["order_purchase_timestamp"]
        .dt.strftime("%Y%m%d")
        .astype("Int64")
    )

    # Item amount including freight
    df["total_item_amount"] = (
        df["price"] + df["freight_value"]
    )

    # Validate dimension references
    required_keys = [
        "customer_key",
        "product_key",
        "seller_key",
        "purchase_date_key"
    ]

    if df[required_keys].isna().any().any():
        raise ValueError(
            "Missing dimension keys in fact_order_items!"
        )

    # Validate composite grain
    if df.duplicated(
        subset=["order_id", "order_item_id"]
    ).any():
        raise ValueError("Duplicate order items found!")

    if len(df) != len(order_items):
        raise ValueError("Order item row count changed!")

    return df[
        [
            "order_id",
            "order_item_id",
            "customer_key",
            "product_key",
            "seller_key",
            "purchase_date_key",
            "price",
            "freight_value",
            "total_item_amount"
        ]
    ].copy()


# =====================================================
# FACT PAYMENTS
# Grain: One row per (order_id, payment_sequential)
# =====================================================

def build_fact_payments(
    payments,
    orders,
    dim_customers,
    dim_payment_type
):

    df = payments.copy()

    # Validate source grain
    if df.duplicated(
        subset=["order_id", "payment_sequential"]
    ).any():
        raise ValueError("Duplicate payment grain!")

    # Attach order information
    df = df.merge(
        orders[
            [
                "order_id",
                "customer_id",
                "order_purchase_timestamp"
            ]
        ],
        on="order_id",
        how="left",
        validate="many_to_one"
    )

    # Attach customer key
    df = df.merge(
        dim_customers[["customer_id", "customer_key"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Attach payment type key
    df = df.merge(
        dim_payment_type[
            ["payment_type", "payment_type_key"]
        ],
        on="payment_type",
        how="left",
        validate="many_to_one"
    )

    # Purchase date key
    df["purchase_date_key"] = (
        df["order_purchase_timestamp"]
        .dt.strftime("%Y%m%d")
        .astype("Int64")
    )

    # One row represents one payment record
    df["payment_count"] = 1

    required_keys = [
        "customer_key",
        "purchase_date_key",
        "payment_type_key"
    ]

    if df[required_keys].isna().any().any():
        raise ValueError(
            "Missing dimension keys in fact_payments!"
        )

    if len(df) != len(payments):
        raise ValueError(
            "Payment row count changed during joins!"
        )

    return df[
        [
            "order_id",
            "payment_sequential",
            "customer_key",
            "purchase_date_key",
            "payment_type_key",
            "payment_installments",
            "payment_value",
            "payment_count"
        ]
    ].copy()


# =====================================================
# FACT REVIEWS
# Grain: One row per Silver review record
# =====================================================

def build_fact_reviews(
    reviews,
    orders,
    dim_customers
):

    df = reviews.copy()

    source_count = len(df)

    # Attach customer ID through Orders
    df = df.merge(
        orders[["order_id", "customer_id"]],
        on="order_id",
        how="left",
        validate="many_to_one"
    )

    # Attach customer surrogate key
    df = df.merge(
        dim_customers[["customer_id", "customer_key"]],
        on="customer_id",
        how="left",
        validate="many_to_one"
    )

    # Review creation date key
    df["review_creation_date_key"] = (
        df["review_creation_date"]
        .dt.strftime("%Y%m%d")
        .astype("Int64")
    )

    # Review answer date key
    df["review_answer_date_key"] = (
        df["review_answer_timestamp"]
        .dt.strftime("%Y%m%d")
        .astype("Int64")
    )

    # Review count measure
    df["review_count"] = 1

    # Sort for repeatable key assignment
    df = df.sort_values(
        [
            "order_id",
            "review_id",
            "review_creation_date"
        ],
        kind="stable"
    ).reset_index(drop=True)

    # Generate unique fact row key
    df.insert(
        0,
        "review_key",
        range(1, len(df) + 1)
    )

    # Validate customer references
    if df["customer_key"].isna().any():
        raise ValueError(
            "Missing customer keys in fact_reviews!"
        )

    if len(df) != source_count:
        raise ValueError(
            "Review row count changed during joins!"
        )

    return df[
        [
            "review_key",
            "review_id",
            "order_id",
            "customer_key",
            "review_creation_date_key",
            "review_answer_date_key",
            "review_score",
            "review_count"
        ]
    ].copy()