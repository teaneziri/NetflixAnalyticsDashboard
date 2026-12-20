
import pandas as pd


def clean_missing_values(df):
    """
    Handle missing values and convert date_added to datetime.
    """

    cleaned_df = df.copy()

    columns_to_fill = [
        "director",
        "cast",
        "country",
        "rating",
        "duration"
    ]

    for column in columns_to_fill:
        cleaned_df[column] = cleaned_df[column].fillna("Unknown")

    cleaned_df["date_added"] = pd.to_datetime(
        cleaned_df["date_added"].str.strip(),
        format="mixed",
        errors="coerce"
    )

    return cleaned_df


def fix_rating_duration_errors(df):
    """
    Correct duration values incorrectly stored in the rating column.
    """

    corrected_df = df.copy()

    # Identify incorrect rating values
    invalid_ratings = corrected_df["rating"].str.contains(
        r"min$",
        case=False,
        na=False
    )

    # Move incorrect rating values into duration
    corrected_df.loc[invalid_ratings, "duration"] = (
        corrected_df.loc[invalid_ratings, "rating"]
    )

    # Replace incorrect ratings with Unknown
    corrected_df.loc[invalid_ratings, "rating"] = "Unknown"

    print("\nDATA CORRECTION")
    print("---------------")
    print(f"Corrected records: {invalid_ratings.sum()}")

    return corrected_df


def transform_duration(df):
    """
    Split duration into numeric value and unit.
    """

    transformed_df = df.copy()

    transformed_df["duration_value"] = transformed_df[
        "duration"
    ].str.extract(r"(\d+)")

    transformed_df["duration_unit"] = transformed_df[
        "duration"
    ].str.extract(r"(min|Season|Seasons)")

    transformed_df["duration_value"] = pd.to_numeric(
        transformed_df["duration_value"],
        errors="coerce"
    )

    return transformed_df


def validate_data(raw_df, transformed_df):
    """
    Validate the cleaned and transformed dataset.
    """

    row_count_valid = len(raw_df) == len(transformed_df)

    unique_ids_valid = transformed_df["show_id"].is_unique

    content_types_valid = transformed_df["type"].isin(
        ["Movie", "TV Show"]
    ).all()

    invalid_dates = (
        raw_df["date_added"].notna() &
        transformed_df["date_added"].isna()
    ).sum()

    dates_valid = invalid_dates == 0

    missing_dates_valid = (
        transformed_df["date_added"].isna().sum()
        == raw_df["date_added"].isna().sum()
    )

    missing_duration_valid = (
        transformed_df["duration_value"].isna().sum()
        == 0
    )

    movies = transformed_df[
        transformed_df["type"] == "Movie"
    ]

    movies_valid = (
        movies.loc[
            movies["duration_value"].notna(),
            "duration_unit"
        ].eq("min").all()
    )

    tv_shows = transformed_df[
        transformed_df["type"] == "TV Show"
    ]

    tv_shows_valid = (
        tv_shows.loc[
            tv_shows["duration_value"].notna(),
            "duration_unit"
        ].isin(["Season", "Seasons"]).all()
    )

    rating_values_valid = ~transformed_df["rating"].str.contains(
        r"min$",
        case=False,
        na=False
    ).any()

    validation_results = {
        "Row count unchanged": row_count_valid,
        "Unique show IDs": unique_ids_valid,
        "Valid content types": content_types_valid,
        "No invalid dates": dates_valid,
        "Original missing dates preserved": missing_dates_valid,
        "No missing duration values": missing_duration_valid,
        "Movie duration units valid": movies_valid,
        "TV Show duration units valid": tv_shows_valid,
        "No duration values in rating": rating_values_valid
    }

    print("\nDATA VALIDATION RESULTS")
    print("-----------------------")

    for check_name, result in validation_results.items():

        status = "PASSED" if result else "FAILED"

        print(f"{check_name}: {status}")

    all_valid = all(validation_results.values())

    print("\nOverall validation:")

    if all_valid:
        print("ALL CHECKS PASSED!")
    else:
        print("SOME CHECKS FAILED!")

    return all_valid


if __name__ == "__main__":

    raw_df = pd.read_csv("data/raw/netflix_titles.csv")

    print("\nOriginal dataset shape:")
    print(raw_df.shape)

    cleaned_df = clean_missing_values(raw_df)

    # Correct rating and duration errors
    cleaned_df = fix_rating_duration_errors(cleaned_df)

    transformed_df = transform_duration(cleaned_df)

    print("\nTransformed dataset shape:")
    print(transformed_df.shape)

    print("\nData types:")
    print(transformed_df.dtypes)

    validation_passed = validate_data(
        raw_df,
        transformed_df
    )

    if validation_passed:

        transformed_df.to_csv(
            "data/processed/netflix_cleaned.csv",
            index=False
        )

        print("\nCleaned dataset saved successfully!")

    else:
        print("\nDataset was not saved because validation failed.")
