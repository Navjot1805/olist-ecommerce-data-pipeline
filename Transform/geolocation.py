from .common import remove_duplicates

def transform_geolocation(df):
    df = df.copy()
    # Remove exact duplication rows
    df = remove_duplicates(df)

    # standardize city names
    df["geolocation_city"] = (
        df["geolocation_city"]
        .astype("string")
        .str.strip()
        .str.lower()
    )
    
    # standardize state names
    df["geolocation_state"] = (
        df["geolocation_state"]
        .astype("string")
        .str.strip()
        .str.upper()
    )

    # Flag invalid coordinates
    df["invalid_coordinates"] = (
        ~df["geolocation_lat"].between(-90,90)
        |
        ~df["geolocation_lng"].between(-180,180)
    )

    print(
    df["geolocation"]["invalid_coordinates"].sum()
)
    return df



