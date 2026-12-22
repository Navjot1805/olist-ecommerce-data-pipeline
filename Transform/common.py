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


def validate_primary_key(df, column):

    if df[column].isna().any():
        raise ValueError(
            f"Null primary keys found in {column}"
        )
    return df
