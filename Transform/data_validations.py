def validate_foreign_key(
    child_df,
    parent_df,
    foreign_key,
    primary_key
):
    # Check missing or invalid foreign key references
    invalid = (
        child_df[foreign_key].isna()
        |
        ~child_df[foreign_key].isin(
            parent_df[primary_key]
        )
    )

    invalid_count = int(invalid.sum())

    # Display validation results
    print(
        f"{foreign_key} -> {primary_key}: "
        f"{invalid_count} invalid references"
    )

    # Raise error if invalid references exist
    if invalid_count > 0:
        raise ValueError(
            f"Foreign key validation failed: "
            f"{foreign_key} ({invalid_count} invalid references)"
        )

    return child_df