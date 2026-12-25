from pathlib import Path
import pandas as pd

from .dimensions import (
    build_dim_customers,
    build_dim_products,
    build_dim_seller,
    build_dim_date,
    build_dim_payment_type,
    build_dim_order_status
)

from .facts import (
    build_fact_orders,
    build_fact_order_items,
    build_fact_payments,
    build_fact_reviews,
    
)


BASE_DIR = Path(__file__).resolve().parent.parent

SILVER_DIR = BASE_DIR / "Silver"
GOLD_DIR = BASE_DIR / "Gold"


def load_silver(filename):

    return pd.read_parquet(
        SILVER_DIR / filename
    )


def run_gold_pipeline():

    print("Starting Silver to Gold Pipeline...")

    GOLD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Load Silver datasets
    customers = load_silver(
        "olist_customers_dataset.parquet"
    )

    products = load_silver(
        "olist_products_dataset.parquet"
    )

    sellers = load_silver(
        "olist_sellers_dataset.parquet"
    )

    orders = load_silver(
        "olist_orders_dataset.parquet"
    )

    order_items = load_silver(
        "olist_order_items_dataset.parquet"
    )

    translations = load_silver(
        "product_category_name_translation.parquet"
    )

    payments = load_silver(
    "olist_order_payments_dataset.parquet"
)
    reviews = load_silver(
    "olist_order_reviews_dataset.parquet"
)


    # Build dimensions
    dim_customers = build_dim_customers(customers)

    dim_products = build_dim_products(
        products,
        translations
    )

    dim_sellers = build_dim_seller(sellers)

    dim_date = build_dim_date(orders)

    dim_order_status = build_dim_order_status(orders)
    dim_payment_type = build_dim_payment_type(payments)

    # Build facts
    fact_orders = build_fact_orders(
        orders,
        dim_customers,
        dim_order_status
    )

    fact_order_items = build_fact_order_items(
        order_items,
        orders,
        dim_products,
        dim_sellers,
        dim_customers,

    )

    dim_payment_type = build_dim_payment_type(
        payments
    )
    fact_payments = build_fact_payments(
    payments,
    orders,
    dim_customers,
    dim_payment_type
)
    fact_reviews = build_fact_reviews(
    reviews,
    orders,
    dim_customers
)


    # Collect outputs
    gold_tables = {
        "dim_customers": dim_customers,
        "dim_products": dim_products,
        "dim_sellers": dim_sellers,
        "dim_date": dim_date,
        "dim_payment_type": dim_payment_type,
        "dim_order_status": dim_order_status,

        "fact_orders": fact_orders,
        "fact_order_items": fact_order_items,
        "fact_payments": fact_payments,
        "fact_reviews": fact_reviews
    }



    # Validate and save
    for name, df in gold_tables.items():

        if not isinstance(df, pd.DataFrame):
            raise TypeError(
                f"{name} is not a DataFrame"
            )

        if df.empty:
            raise ValueError(
                f"{name} is empty"
            )

        output_path = GOLD_DIR / f"{name}.parquet"

        df.to_parquet(
            output_path,
            index=False
        )

        print(
            f"Saved {name}: {len(df)} rows"
        )

    print("Gold Pipeline Completed!")