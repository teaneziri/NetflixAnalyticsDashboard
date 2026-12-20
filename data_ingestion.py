
import pandas as pd


def load_data(file_path):
    """
    Load CSV dataset into a Pandas DataFrame.
    """
    df = pd.read_csv(file_path)

    return df


if __name__ == "__main__":

    # Load Netflix dataset
    file_path = "data/raw/netflix_titles.csv"

    raw_df = load_data(file_path)

    # Display first 5 records
    print("\nFirst 5 records:")
    print(raw_df.head())

    # Dataset dimensions
    print("\nDataset shape:")
    print(raw_df.shape)

    # Dataset columns
    print("\nDataset columns:")
    print(raw_df.columns)

    # Dataset information
    print("\nDataset information:")
    raw_df.info()

    # Missing values
    print("\nMissing values:")
    print(raw_df.isnull().sum())

    # Duplicate records
    print("\nDuplicate records:")
    print(raw_df.duplicated().sum())



# Display records with missing director
print("\nRecords with missing director:")
print(raw_df[raw_df["director"].isnull()][
    ["title", "type", "director"]
].head(10))


# Display records with missing country
print("\nRecords with missing country:")
print(raw_df[raw_df["country"].isnull()][
    ["title", "type", "country"]
].head(10))


# Display records with missing rating
print("\nRecords with missing rating:")
print(raw_df[raw_df["rating"].isnull()][
    ["title", "type", "rating"]
])


# Display records with missing duration
print("\nRecords with missing duration:")
print(raw_df[raw_df["duration"].isnull()][
    ["title", "type", "duration"]
])


# Missing values by content type

print("\nMissing values by content type:")

print(
    raw_df.groupby("type")[
        ["director", "cast", "country", "rating", "duration"]
    ].apply(lambda group: group.isnull().sum())
)

print("\nRecords with missing duration:")

missing_duration = raw_df[raw_df["duration"].isnull()]

print(missing_duration.to_string(index=False))

print("\nRecords with missing duration:")

missing_duration = raw_df[raw_df["duration"].isnull()]

print(missing_duration.to_string(index=False))