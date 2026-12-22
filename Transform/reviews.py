import pandas as pd

from .common import (
    convert_dates
)


def transform_reviews(df):

    df = df.copy()

    # 1. Convert timestamps
    df = convert_dates(
        df,
        [
            "review_creation_date",
            "review_answer_timestamp"
        ]
    )

    # 2. Validate review scores
    invalid_scores = (
        df["review_score"].isna()
        |
        ~df["review_score"].between(1, 5)
    )

    if invalid_scores.any():
        raise ValueError(
            "Invalid review scores found"
        )

    # 3. Preserve optional missing comments
    optional_columns = [
        "review_comment_title",
        "review_comment_message"
    ]

    for col in optional_columns:

        df[col] = (
            df[col]
            .astype("string")
            .str.strip()
        )

    return df