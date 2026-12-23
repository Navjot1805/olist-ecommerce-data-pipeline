import pandas as pd


def standardize_strings(df, columns):

    for col in columns:
        df[col] = df[col].astype("string").str.strip()

    return df


def convert_dates(df, columns):

    for col in columns:
        df[col] = pd.to_datetime(
            df[col],
            errors="coerce"
        )

    return df


def remove_duplicates(df):

    return df.drop_duplicates()


def validate_primary_key(df, columns):

    # Support single and composite primary keys
    if isinstance(columns, str):
        columns = [columns]

    # Check NULL values in primary key columns
    if df[columns].isna().any().any():
        raise ValueError(
            f"Null values found in primary key: {columns}"
        )

    # Check duplicate primary key combinations
    if df.duplicated(subset=columns).any():
        raise ValueError(
            f"Duplicate primary keys found: {columns}"
        )

    return df
