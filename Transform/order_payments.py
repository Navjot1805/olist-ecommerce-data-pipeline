from .common import (
    validate_primary_key,
    standardize_strings
)


def transform_order_payment(df):

    df = df.copy()

    # ======================================
    # STEP 1: VALIDATE PAYMENT VALUES
    # ======================================

    # Missing payment values are invalid
    if df["payment_value"].isna().any():
        raise ValueError(
            "Missing payment values found!"
        )

    # Negative payment values are invalid
    if (df["payment_value"] < 0).any():
        raise ValueError(
            "Negative payment values found!"
        )

    # ======================================
    # STEP 2: EXAMINE ZERO PAYMENTS
    # ======================================

    zero_payments = df[
        df["payment_value"] == 0
    ]

    print(
        f"Zero payment records: {len(zero_payments)}"
    )

    # Preserve zero payments for investigation
    # Do not delete or replace them

    # ======================================
    # STEP 3: VALIDATE PAYMENT SEQUENCE
    # ======================================

    if df["payment_sequential"].isna().any():
        raise ValueError(
            "Missing payment sequence numbers!"
        )

    if (df["payment_sequential"] < 1).any():
        raise ValueError(
            "Invalid payment sequence numbers!"
        )

    # ======================================
    # STEP 4: VALIDATE COMPOSITE PRIMARY KEY
    # ======================================

    df = validate_primary_key(
        df,
        ["order_id", "payment_sequential"]
    )

    # ======================================
    # STEP 5: STANDARDIZE PAYMENT TYPE
    # ======================================

    df = standardize_strings(
        df,
        ["payment_type"]
    )

    df["payment_type"] = (
        df["payment_type"]
        .str.lower()
        .str.replace(" ", "_", regex=False)
    )

    # ======================================
    # STEP 6: VALIDATE PAYMENT TYPE
    # ======================================

    if (
        df["payment_type"].isna()
        |
        df["payment_type"].eq("").fillna(False)
    ).any():
        raise ValueError(
            "Missing or empty payment types found!"
        )

    # ======================================
    # STEP 7: RETURN CLEANED DATA
    # ======================================

    print("Payment transformation completed!")

    return df