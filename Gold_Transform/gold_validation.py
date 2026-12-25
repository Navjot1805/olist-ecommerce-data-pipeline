import pandas as pd
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

SILVER_DIR = BASE_DIR / "Silver"
GOLD_DIR = BASE_DIR / "Gold"


# =====================================================
# LOAD DATASETS
# =====================================================

def load_gold(name):
    return pd.read_parquet(
        GOLD_DIR / f"{name}.parquet"
    )


def load_silver(filename):
    return pd.read_parquet(
        SILVER_DIR / filename
    )


# =====================================================
# PRIMARY KEY VALIDATION
# =====================================================

def validate_primary_key(df, columns, table_name):

    if isinstance(columns, str):
        columns = [columns]

    if df[columns].isna().any().any():
        raise ValueError(
            f"{table_name}: NULL primary keys found!"
        )

    if df.duplicated(subset=columns).any():
        raise ValueError(
            f"{table_name}: Duplicate primary keys found!"
        )

    print(f"PASS: {table_name} primary key")


# =====================================================
# FOREIGN KEY VALIDATION
# =====================================================

def validate_foreign_key(
    child_df,
    parent_df,
    foreign_key,
    primary_key,
    table_name
):

    invalid = (
        child_df[foreign_key].isna()
        |
        ~child_df[foreign_key].isin(
            parent_df[primary_key]
        )
    )

    invalid_count = int(invalid.sum())

    if invalid_count > 0:
        raise ValueError(
            f"{table_name}: {invalid_count} invalid "
            f"{foreign_key} references!"
        )

    print(
        f"PASS: {table_name}.{foreign_key} "
        f"-> {primary_key}"
    )


# =====================================================
# ROW COUNT VALIDATION
# =====================================================

def validate_row_count(
    silver_df,
    gold_df,
    table_name
):

    if len(silver_df) != len(gold_df):
        raise ValueError(
            f"{table_name}: Row count mismatch! "
            f"Silver={len(silver_df)}, "
            f"Gold={len(gold_df)}"
        )

    print(f"PASS: {table_name} row count")


# =====================================================
# FINANCIAL RECONCILIATION
# =====================================================

def validate_financial_total(
    silver_df,
    gold_df,
    column,
    table_name
):

    silver_total = silver_df[column].sum()
    gold_total = gold_df[column].sum()

    if abs(silver_total - gold_total) > 0.01:
        raise ValueError(
            f"{table_name}: Financial total mismatch! "
            f"Silver={silver_total}, "
            f"Gold={gold_total}"
        )

    print(
        f"PASS: {table_name} financial total "
        f"({gold_total:.2f})"
    )


# =====================================================
# MAIN GOLD VALIDATION
# =====================================================

def run_gold_validations():

    print("\n======================================")
    print("STARTING GOLD DATA QUALITY VALIDATION")
    print("======================================")

    # Load dimensions
    dim_customers = load_gold("dim_customers")
    dim_products = load_gold("dim_products")
    dim_sellers = load_gold("dim_sellers")
    dim_date = load_gold("dim_date")
    dim_payment_type = load_gold("dim_payment_type")
    dim_order_status = load_gold("dim_order_status")

    # Load facts
    fact_orders = load_gold("fact_orders")
    fact_order_items = load_gold("fact_order_items")
    fact_payments = load_gold("fact_payments")
    fact_reviews = load_gold("fact_reviews")

    # Load Silver datasets
    silver_orders = load_silver(
        "olist_orders_dataset.parquet"
    )

    silver_order_items = load_silver(
        "olist_order_items_dataset.parquet"
    )

    silver_payments = load_silver(
        "olist_order_payments_dataset.parquet"
    )

    silver_reviews = load_silver(
        "olist_order_reviews_dataset.parquet"
    )

    # ======================================
    # PRIMARY KEY CHECKS
    # ======================================

    validate_primary_key(
        dim_customers,
        "customer_key",
        "dim_customers"
    )

    validate_primary_key(
        dim_products,
        "product_key",
        "dim_products"
    )

    validate_primary_key(
        dim_sellers,
        "seller_key",
        "dim_sellers"
    )

    validate_primary_key(
        dim_date,
        "date_key",
        "dim_date"
    )

    validate_primary_key(
        fact_orders,
        "order_id",
        "fact_orders"
    )

    validate_primary_key(
        fact_order_items,
        ["order_id", "order_item_id"],
        "fact_order_items"
    )

    validate_primary_key(
        fact_payments,
        ["order_id", "payment_sequential"],
        "fact_payments"
    )

    validate_primary_key(
        fact_reviews,
        "review_key",
        "fact_reviews"
    )

    validate_primary_key(
        dim_payment_type,
        "payment_type_key",
        "dim_payment_type"
)
    validate_primary_key(
    dim_order_status,
    "order_status_key",
    "dim_order_status"
)

    # ======================================
    # FOREIGN KEY CHECKS
    # ======================================

    validate_foreign_key(
        fact_orders,
        dim_customers,
        "customer_key",
        "customer_key",
        "fact_orders"
    )

    validate_foreign_key(
        fact_order_items,
        dim_customers,
        "customer_key",
        "customer_key",
        "fact_order_items"
    )

    validate_foreign_key(
        fact_order_items,
        dim_products,
        "product_key",
        "product_key",
        "fact_order_items"
    )

    validate_foreign_key(
        fact_order_items,
        dim_sellers,
        "seller_key",
        "seller_key",
        "fact_order_items"
    )

    validate_foreign_key(
        fact_payments,
        dim_customers,
        "customer_key",
        "customer_key",
        "fact_payments"
    )

    validate_foreign_key(
        fact_reviews,
        dim_customers,
        "customer_key",
        "customer_key",
        "fact_reviews"
    )
    validate_foreign_key(
    fact_payments,
    dim_payment_type,
    "payment_type_key",
    "payment_type_key",
    "fact_payments"
)
    validate_foreign_key(
    fact_orders,
    dim_order_status,
    "order_status_key",
    "order_status_key",
    "fact_orders"
)

    # ======================================
    # DATE DIMENSION VALIDATION
    # ======================================

    date_relationships = [
        (fact_orders, "purchase_date_key", "fact_orders"),
        (fact_orders, "delivered_date_key", "fact_orders"),
        (fact_order_items, "purchase_date_key", "fact_order_items"),
        (fact_payments, "purchase_date_key", "fact_payments"),
        (fact_reviews, "review_creation_date_key", "fact_reviews"),
        (fact_reviews, "review_answer_date_key", "fact_reviews")
    ]

    for df, date_column, table_name in date_relationships:

        invalid = (
            df[date_column].notna()
            &
            ~df[date_column].isin(dim_date["date_key"])
        )

        if invalid.any():
            raise ValueError(
                f"{table_name}: Invalid {date_column}!"
            )

        print(
            f"PASS: {table_name}.{date_column}"
        )

    # ======================================
    # ROW COUNT VALIDATION
    # ======================================

    validate_row_count(
        silver_orders,
        fact_orders,
        "fact_orders"
    )

    validate_row_count(
        silver_order_items,
        fact_order_items,
        "fact_order_items"
    )

    validate_row_count(
        silver_payments,
        fact_payments,
        "fact_payments"
    )

    validate_row_count(
        silver_reviews,
        fact_reviews,
        "fact_reviews"
    )

    # ======================================
    # FINANCIAL VALIDATION
    # ======================================

    validate_financial_total(
        silver_order_items,
        fact_order_items,
        "price",
        "fact_order_items"
    )

    validate_financial_total(
        silver_order_items,
        fact_order_items,
        "freight_value",
        "fact_order_items"
    )

    validate_financial_total(
        silver_payments,
        fact_payments,
        "payment_value",
        "fact_payments"
    )

    # ======================================
    # BUSINESS RULES
    # ======================================

    if (fact_order_items["price"] < 0).any():
        raise ValueError("Negative item prices found!")

    if (fact_order_items["freight_value"] < 0).any():
        raise ValueError("Negative freight values found!")

    if (fact_payments["payment_value"] < 0).any():
        raise ValueError("Negative payment values found!")

    if not fact_reviews["review_score"].between(1, 5).all():
        raise ValueError("Invalid review scores found!")

    print("PASS: Business rules")

    print("\n======================================")
    print("GOLD DATA QUALITY VALIDATION PASSED")
    print("======================================")