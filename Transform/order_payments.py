from .common import (
    validate_primary_key,
    remove_duplicates,
    convert_dates,
    standardize_strings
    )

def transform_order_payment(df):

    df =df.copy()

    # Validate payment_value >= 0.
    if not (df["payment_value"] >= 0).any():
        raise ValueError("Payment found Zero!")

    # Examine zero-payment records.
    zero_payments = df[df["payment_value"] == 0]

    print("Zero payment records:")
    print(zero_payments)

    # Validate payment sequence numbers
    if df["payment_sequence"].isna().any():
        raise ValueError("Missing payment sequence numbers!")

    # Check positive sequence numbers
    if (df["payment_sequential"] < 1).any():
        raise ValueError("Invalid payment sequence numbers!")

    # Check duplicate sequences within an order
    duplicates = df.duplicated(
        subset=["order_id", "payment_sequential"]
    )

    if duplicates.any():
        raise ValueError("Duplicate payment sequence numbers!")

    df = standardize_strings(
        df,
        "payment_type"
        .str.strip()
        .str.lower()
        .str.replace(" ","_")
    )
   
    return df