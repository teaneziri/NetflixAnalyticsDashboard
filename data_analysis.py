
import pandas as pd


def load_cleaned_data(file_path):
    """
    Load the cleaned Netflix dataset.
    """

    df = pd.read_csv(file_path)

    df["date_added"] = pd.to_datetime(df["date_added"])

    return df


def analyze_content_types(df):
    """
    Analyze the number and percentage of Movies and TV Shows.
    """

    content_counts = df["type"].value_counts()
    total_titles = len(df)

    print("\nCONTENT TYPE ANALYSIS")
    print("---------------------")

    for content_type, count in content_counts.items():

        percentage = (count / total_titles) * 100

        print(f"{content_type}: {count}")
        print(f"Percentage: {percentage:.2f}%")
        print()


def analyze_countries(df):
    """
    Analyze the countries with the most Netflix titles.
    """

    countries = df["country"]

    countries = countries.str.split(",")
    countries = countries.explode()
    countries = countries.str.strip()
    countries = countries[countries != "Unknown"]

    country_counts = countries.value_counts()
    top_countries = country_counts.head(10)

    print("\nTOP 10 COUNTRIES BY NETFLIX TITLES")
    print("---------------------------------")

    print(top_countries)


def analyze_release_years(df):
    """
    Analyze the years with the most released titles.
    """

    year_counts = df["release_year"].value_counts()
    top_years = year_counts.head(10)

    print("\nTOP 10 RELEASE YEARS")
    print("--------------------")

    print(top_years)


def analyze_date_added(df):
    """
    Analyze the years when titles were added to Netflix.
    """

    added_years = df["date_added"].dt.year

    added_years = added_years.dropna()
    added_years = added_years.astype(int)

    year_counts = added_years.value_counts()
    top_years = year_counts.head(10)

    print("\nTOP 10 YEARS WHEN TITLES WERE ADDED TO NETFLIX")
    print("----------------------------------------------")

    print(top_years)


def analyze_movie_duration(df):
    """
    Analyze movie duration in minutes.
    """

    movies = df[df["type"] == "Movie"]

    average_duration = movies["duration_value"].mean()
    shortest_movie = movies["duration_value"].min()
    longest_movie = movies["duration_value"].max()

    print("\nMOVIE DURATION ANALYSIS")
    print("----------------------")

    print(f"Average duration: {average_duration:.2f} minutes")
    print(f"Shortest movie: {shortest_movie} minutes")
    print(f"Longest movie: {longest_movie} minutes")


def analyze_tv_show_seasons(df):
    """
    Analyze the number of seasons in TV Shows.
    """

    tv_shows = df[df["type"] == "TV Show"]

    average_seasons = tv_shows["duration_value"].mean()
    minimum_seasons = tv_shows["duration_value"].min()
    maximum_seasons = tv_shows["duration_value"].max()

    print("\nTV SHOW SEASONS ANALYSIS")
    print("-----------------------")

    print(f"Average seasons: {average_seasons:.2f}")
    print(f"Minimum seasons: {minimum_seasons}")
    print(f"Maximum seasons: {maximum_seasons}")


def analyze_content_rating(df):
    """
    Analyze the distribution of Netflix content ratings.
    """

    ratings = df["rating"]

    ratings = ratings[ratings != "Unknown"]

    rating_counts = ratings.value_counts()

    print("\nCONTENT RATING ANALYSIS")
    print("-----------------------")

    print(rating_counts)


def analyze_content_rating_by_type(df):
    """
    Compare content ratings between Movies and TV Shows.
    """

    # 1. Filter Movies
    movies = df[df["type"] == "Movie"]

    # 2. Filter TV Shows
    tv_shows = df[df["type"] == "TV Show"]

    # 3. Exclude Unknown ratings
    movie_ratings = movies[
        movies["rating"] != "Unknown"
    ]["rating"]

    tv_ratings = tv_shows[
        tv_shows["rating"] != "Unknown"
    ]["rating"]

    # 4. Count ratings separately
    movie_rating_counts = movie_ratings.value_counts()

    tv_rating_counts = tv_ratings.value_counts()

    # 5. Display results
    print("\nCONTENT RATINGS BY TYPE")
    print("-----------------------")

    print("\nMOVIES")
    print(movie_rating_counts)

    print("\nTV SHOWS")
    print(tv_rating_counts)


if __name__ == "__main__":

    netflix_df = load_cleaned_data(
        "data/processed/netflix_cleaned.csv"
    )

    analyze_content_types(netflix_df)

    analyze_countries(netflix_df)

    analyze_release_years(netflix_df)

    analyze_date_added(netflix_df)

    analyze_movie_duration(netflix_df)

    analyze_tv_show_seasons(netflix_df)

    analyze_content_rating(netflix_df)

    analyze_content_rating_by_type(netflix_df)
