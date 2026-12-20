
import io
import re

import pandas as pd
import streamlit as st
import plotly.express as px


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Netflix Analytics Dashboard",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# 2. CUSTOM CSS
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #F3F5FA;
    color: #26334A;
}

[data-testid="stHeader"] {
    background-color: #F3F5FA;
}

[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {
    background-color: #E9EEF7;
}

h1, h2, h3 {
    color: #26334A;
}

p, label {
    color: #526078;
}

[data-testid="stMetric"] {
    background-color: white;
    border: 1px solid #E4E9F2;
    padding: 18px;
    border-radius: 14px;
    box-shadow: 0 2px 8px rgba(38, 51, 74, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #718096;
}

[data-testid="stMetricValue"] {
    color: #26334A;
}

[data-testid="stPlotlyChart"] {
    background-color: white;
    border: 1px solid #E4E9F2;
    border-radius: 14px;
    padding: 10px;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E4E9F2;
    border-left: 5px solid;
    min-height: 125px;
    box-shadow: 0 2px 8px rgba(38, 51, 74, 0.04);
}

.metric-label {
    color: #718096;
    font-size: 14px;
    margin-bottom: 8px;
}

.metric-value {
    color: #26334A;
    font-size: 27px;
    font-weight: 700;
}

.metric-icon {
    font-size: 23px;
    margin-bottom: 8px;
}

.dashboard-caption {
    color: #8490A5;
    font-size: 14px;
}

hr {
    border-color: #E1E6EF;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. HEADER AND FILE UPLOAD
# ==========================================

st.title("🎬 Netflix Analytics Dashboard")

st.markdown(
    """
    <p class="dashboard-caption">
        Explore Netflix Movies and TV Shows through
        interactive data analysis and visual insights.
    </p>
    """,
    unsafe_allow_html=True
)

st.divider()

uploaded_file = st.file_uploader(
    "📂 Upload your Netflix dataset",
    type=["csv"],
    help="Upload the original netflix_titles.csv file."
)

if uploaded_file is None:

    st.info(
        "Upload your netflix_titles.csv file "
        "to start exploring the dashboard."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📤 Upload")
        st.write("Upload your original Netflix CSV dataset.")

    with col2:
        st.markdown("### 🧹 Prepare")
        st.write("The dashboard automatically cleans the data.")

    with col3:
        st.markdown("### 📊 Explore")
        st.write("Explore interactive charts and insights.")

    st.stop()


# ==========================================
# 4. DATA LOADING AND CLEANING
# ==========================================

@st.cache_data
def prepare_data(file_bytes):

    df = pd.read_csv(io.BytesIO(file_bytes))

    required_columns = [
        "show_id",
        "type",
        "title",
        "director",
        "cast",
        "country",
        "date_added",
        "release_year",
        "rating",
        "duration",
        "listed_in",
        "description"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Missing required columns: "
            + ", ".join(missing_columns)
        )

    df = df[required_columns].copy()

    # Clean text columns
    text_columns = df.select_dtypes(
        include=["object", "str"]
    ).columns

    for column in text_columns:
        df[column] = df[column].str.strip()

    # Correct durations incorrectly stored in rating
    duration_pattern = r"^\d+\s+min$"

    incorrect_rating = df["rating"].str.match(
        duration_pattern,
        na=False
    )

    correction_mask = (
        incorrect_rating & df["duration"].isna()
    )

    df.loc[correction_mask, "duration"] = (
        df.loc[correction_mask, "rating"]
    )

    df.loc[correction_mask, "rating"] = "Unknown"

    # Fill missing text values
    columns_to_fill = [
        "type",
        "title",
        "director",
        "cast",
        "country",
        "rating",
        "duration",
        "listed_in",
        "description"
    ]

    for column in columns_to_fill:
        df[column] = df[column].fillna("Unknown")

    # Clean dates
    df["date_added"] = pd.to_datetime(
        df["date_added"],
        format="mixed",
        errors="coerce"
    )

    # Clean release year
    df["release_year"] = pd.to_numeric(
        df["release_year"],
        errors="coerce"
    )

    # Extract duration value
    df["duration_value"] = pd.to_numeric(
        df["duration"].str.extract(r"(\d+)")[0],
        errors="coerce"
    )

    # Extract duration unit
    df["duration_unit"] = (
        df["duration"]
        .str.extract(r"(\D+)$")[0]
        .str.strip()
        .str.lower()
    )

    # Remove duplicate show IDs
    df = df.drop_duplicates(
        subset=["show_id"]
    )

    return df


try:

    netflix_df = prepare_data(
        uploaded_file.getvalue()
    )

except Exception as error:

    st.error(f"Unable to process dataset: {error}")
    st.stop()


if netflix_df.empty:
    st.error("The uploaded dataset contains no records.")
    st.stop()


if netflix_df["release_year"].notna().sum() == 0:
    st.error("No valid release years were found in the dataset.")
    st.stop()


# ==========================================
# 5. HELPER FUNCTIONS
# ==========================================

def metric_card(label, value, icon, color):

    st.markdown(
        f"""
        <div class="metric-card"
             style="border-left-color: {color};">
            <div class="metric-icon">{icon}</div>
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def style_chart(fig, height=420):

    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Arial",
            color="#526078"
        ),
        title_font=dict(
            size=18,
            color="#26334A"
        ),
        height=height,
        margin=dict(
            l=20,
            r=20,
            t=65,
            b=40
        )
    )

    return fig


def get_country_list(df):

    countries = (
        df["country"]
        .str.split(",")
        .explode()
        .str.strip()
    )

    countries = countries[
        countries.notna()
        & (countries != "")
        & (countries != "Unknown")
    ]

    return sorted(countries.unique().tolist())


# ==========================================
# 6. SIDEBAR FILTERS
# ==========================================

st.sidebar.title("🔎 Dashboard Filters")

st.sidebar.caption(
    "Customize your data exploration."
)

content_filter = st.sidebar.selectbox(
    "Content Type",
    ["All Content", "Movies", "TV Shows"]
)

country_options = get_country_list(netflix_df)

selected_country = st.sidebar.selectbox(
    "Country",
    ["All Countries"] + country_options
)

year_min = int(netflix_df["release_year"].min())
year_max = int(netflix_df["release_year"].max())

selected_years = st.sidebar.slider(
    "Release Year Range",
    min_value=year_min,
    max_value=year_max,
    value=(year_min, year_max)
)

st.sidebar.divider()

st.sidebar.markdown(
    """
    **About this dashboard**

    Explore Netflix content distribution,
    countries, genres, release trends,
    durations and content ratings.
    """
)

st.sidebar.caption(
    f"File: {uploaded_file.name}"
)


# ==========================================
# 7. APPLY FILTERS
# ==========================================

filtered_df = netflix_df.copy()

if content_filter == "Movies":

    filtered_df = filtered_df[
        filtered_df["type"] == "Movie"
    ]

elif content_filter == "TV Shows":

    filtered_df = filtered_df[
        filtered_df["type"] == "TV Show"
    ]


filtered_df = filtered_df[
    filtered_df["release_year"].between(
        selected_years[0],
        selected_years[1]
    )
].copy()


# Country filter
if selected_country != "All Countries":

    country_mask = (
        filtered_df["country"]
        .str.split(",")
        .apply(
            lambda values: selected_country
            in [value.strip() for value in values]
        )
    )

    filtered_df = filtered_df[country_mask].copy()


if filtered_df.empty:

    st.warning(
        "No titles found for the selected filters. "
        "Please choose different filters."
    )

    st.stop()


# ==========================================
# 8. DATASET OVERVIEW
# ==========================================

st.subheader("📊 Dataset Overview")

total_titles = len(filtered_df)
total_columns = len(filtered_df.columns)

movie_count = len(
    filtered_df[filtered_df["type"] == "Movie"]
)

tv_show_count = len(
    filtered_df[filtered_df["type"] == "TV Show"]
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    metric_card(
        "Total Titles",
        f"{total_titles:,}",
        "🎬",
        "#65A9D8"
    )

with col2:
    metric_card(
        "Movies",
        f"{movie_count:,}",
        "🎥",
        "#EF7894"
    )

with col3:
    metric_card(
        "TV Shows",
        f"{tv_show_count:,}",
        "📺",
        "#9879D5"
    )

with col4:
    metric_card(
        "Total Columns",
        total_columns,
        "📋",
        "#E8B65C"
    )


# ==========================================
# 9. CONTENT DISTRIBUTION
# ==========================================

st.divider()

st.subheader("🎞️ Content Distribution")

movie_percentage = movie_count / total_titles * 100
tv_percentage = tv_show_count / total_titles * 100

col1, col2 = st.columns(2)

with col1:
    metric_card(
        "Movies",
        f"{movie_count:,} ({movie_percentage:.2f}%)",
        "🎥",
        "#EF7894"
    )

with col2:
    metric_card(
        "TV Shows",
        f"{tv_show_count:,} ({tv_percentage:.2f}%)",
        "📺",
        "#9879D5"
    )


st.subheader("Movies vs TV Shows")

overall_content = filtered_df["type"].value_counts()

content_data = pd.DataFrame({
    "Content Type": ["Movies", "TV Shows"],
    "Number of Titles": [
        overall_content.get("Movie", 0),
        overall_content.get("TV Show", 0)
    ]
})

fig = px.pie(
    content_data,
    names="Content Type",
    values="Number of Titles",
    title="Netflix Content Distribution",
    hole=0.55,
    color="Content Type",
    color_discrete_map={
        "Movies": "#EF7894",
        "TV Shows": "#9879D5"
    }
)

fig.update_traces(
    textinfo="label+percent"
)

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)


# ==========================================
# 10. TOP 10 COUNTRIES
# ==========================================

st.divider()

st.subheader("🌍 Top 10 Countries")

countries = (
    filtered_df["country"]
    .str.split(",")
    .explode()
    .str.strip()
)

countries = countries[
    countries.notna()
    & (countries != "")
    & (countries != "Unknown")
]

country_counts = countries.value_counts().head(10)

country_data = country_counts.reset_index()

country_data.columns = [
    "Country",
    "Number of Titles"
]

if not country_data.empty:

    fig = px.bar(
        country_data,
        x="Number of Titles",
        y="Country",
        orientation="h",
        title="Top 10 Countries by Netflix Titles",
        text="Number of Titles",
        color="Country",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        showlegend=False
    )

    st.plotly_chart(
        style_chart(fig, 450),
        use_container_width=True
    )

else:
    st.info("No country information available.")


# ==========================================
# 11. POPULAR GENRES
# ==========================================

st.divider()

st.subheader("🎭 Popular Genres")

genres = (
    filtered_df["listed_in"]
    .str.split(",")
    .explode()
    .str.strip()
)

genres = genres[
    genres.notna()
    & (genres != "")
    & (genres != "Unknown")
]

genre_counts = genres.value_counts().head(10)

genre_data = genre_counts.reset_index()

genre_data.columns = [
    "Genre",
    "Number of Titles"
]

if not genre_data.empty:

    fig = px.bar(
        genre_data,
        x="Number of Titles",
        y="Genre",
        orientation="h",
        title="Top 10 Most Common Genres",
        text="Number of Titles",
        color="Genre",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig.update_layout(
        yaxis={"categoryorder": "total ascending"},
        showlegend=False
    )

    st.plotly_chart(
        style_chart(fig, 450),
        use_container_width=True
    )

else:
    st.info("No genre information available.")


# ==========================================
# 12. RELEASE YEAR ANALYSIS
# ==========================================

st.divider()

st.subheader("📅 Top 10 Release Years")

year_counts = (
    filtered_df["release_year"]
    .value_counts()
    .head(10)
)

year_data = year_counts.reset_index()

year_data.columns = [
    "Release Year",
    "Number of Titles"
]

year_data["Release Year"] = (
    year_data["Release Year"].astype(int).astype(str)
)

fig = px.bar(
    year_data,
    x="Release Year",
    y="Number of Titles",
    title="Top 10 Years by Number of Netflix Titles",
    text="Number of Titles",
    color="Number of Titles",
    color_continuous_scale=[
        "#D8E9F8",
        "#65A9D8",
        "#4777B8"
    ]
)

fig.update_layout(
    showlegend=False,
    coloraxis_showscale=False
)

st.plotly_chart(
    style_chart(fig),
    use_container_width=True
)


# ==========================================
# 13. TITLES ADDED TO NETFLIX OVER TIME
# ==========================================

st.divider()

st.subheader("📥 Content Added to Netflix Over Time")

added_years = (
    filtered_df["date_added"]
    .dropna()
    .dt.year
    .astype(int)
)

added_year_counts = (
    added_years.value_counts()
    .sort_index()
)

added_year_data = added_year_counts.reset_index()

added_year_data.columns = [
    "Year Added",
    "Number of Titles"
]

if not added_year_data.empty:

    fig = px.line(
        added_year_data,
        x="Year Added",
        y="Number of Titles",
        markers=True,
        title="Netflix Content Additions by Year",
        color_discrete_sequence=["#9879D5"]
    )

    fig.update_traces(
        line=dict(width=3),
        marker=dict(size=9)
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

    st.caption(
        "This chart shows when titles were added to Netflix, "
        "not when they were originally released."
    )

else:
    st.info("No date information available.")


# ==========================================
# 14. MOVIE DURATION ANALYSIS
# ==========================================

st.divider()

st.subheader("🎥 Movie Duration Analysis")

movies = filtered_df[
    filtered_df["type"] == "Movie"
]

movie_durations = movies[
    movies["duration_unit"].str.startswith(
        "min",
        na=False
    )
]["duration_value"].dropna()

if not movie_durations.empty:

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card(
            "Average Duration",
            f"{movie_durations.mean():.2f} min",
            "⏱️",
            "#E8B65C"
        )

    with col2:
        metric_card(
            "Shortest Movie",
            f"{movie_durations.min():.0f} min",
            "⚡",
            "#65B995"
        )

    with col3:
        metric_card(
            "Longest Movie",
            f"{movie_durations.max():.0f} min",
            "🎞️",
            "#65A9D8"
        )

    fig = px.histogram(
        pd.DataFrame({
            "Duration (minutes)": movie_durations
        }),
        x="Duration (minutes)",
        nbins=30,
        title="Distribution of Movie Durations",
        color_discrete_sequence=["#65A9D8"]
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

else:
    st.info("No movie duration information available.")


# ==========================================
# 15. TV SHOW SEASONS ANALYSIS
# ==========================================

st.divider()

st.subheader("📺 TV Show Seasons Analysis")

tv_shows = filtered_df[
    filtered_df["type"] == "TV Show"
]

seasons = tv_shows[
    tv_shows["duration_unit"].str.startswith(
        "season",
        na=False
    )
]["duration_value"].dropna()

if not seasons.empty:

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card(
            "Average Seasons",
            f"{seasons.mean():.2f}",
            "📊",
            "#9879D5"
        )

    with col2:
        metric_card(
            "Minimum Seasons",
            f"{seasons.min():.0f}",
            "📗",
            "#65B995"
        )

    with col3:
        metric_card(
            "Maximum Seasons",
            f"{seasons.max():.0f}",
            "🏆",
            "#E8B65C"
        )

    fig = px.histogram(
        pd.DataFrame({
            "Number of Seasons": seasons
        }),
        x="Number of Seasons",
        title="Distribution of TV Show Seasons",
        color_discrete_sequence=["#9879D5"]
    )

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

else:
    st.info("No TV Show season information available.")


# ==========================================
# 16. CONTENT RATING ANALYSIS
# ==========================================

st.divider()

st.subheader("🔞 Content Rating Analysis")

ratings = filtered_df[
    filtered_df["rating"] != "Unknown"
]["rating"]

rating_counts = ratings.value_counts()

rating_data = rating_counts.reset_index()

rating_data.columns = [
    "Rating",
    "Number of Titles"
]

if not rating_data.empty:

    fig = px.bar(
        rating_data,
        x="Rating",
        y="Number of Titles",
        title="Netflix Content Rating Distribution",
        text="Number of Titles",
        color="Rating",
        color_discrete_sequence=px.colors.qualitative.Pastel
    )

    fig.update_layout(showlegend=False)

    st.plotly_chart(
        style_chart(fig),
        use_container_width=True
    )

else:
    st.info("No rating information available.")


# ==========================================
# 17. RATINGS BY CONTENT TYPE
# ==========================================

st.subheader("Content Ratings: Movies vs TV Shows")

movie_ratings = movies[
    movies["rating"] != "Unknown"
]["rating"]

tv_ratings = tv_shows[
    tv_shows["rating"] != "Unknown"
]["rating"]

rating_comparison = pd.DataFrame({
    "Movies": movie_ratings.value_counts(),
    "TV Shows": tv_ratings.value_counts()
}).fillna(0).astype(int)

rating_comparison.index.name = "Rating"

rating_comparison = rating_comparison.reset_index()

rating_comparison = rating_comparison.sort_values(
    by="Movies",
    ascending=False
)

if not rating_comparison.empty:

    fig = px.bar(
        rating_comparison,
        x="Rating",
        y=["Movies", "TV Shows"],
        barmode="group",
        title="Content Ratings by Type",
        color_discrete_sequence=[
            "#EF7894",
            "#9879D5"
        ]
    )

    st.plotly_chart(
        style_chart(fig, 450),
        use_container_width=True
    )

else:
    st.info("No rating comparison available.")


# ==========================================
# 18. DATA PREVIEW
# ==========================================

st.divider()

st.subheader("🔍 Data Preview")

st.write(
    "Explore the records from the uploaded and prepared dataset."
)

st.dataframe(
    filtered_df.head(20),
    use_container_width=True,
    hide_index=True
)

st.caption(
    f"Showing the first {min(20, len(filtered_df))} "
    f"of {len(filtered_df):,} filtered records."
)


# ==========================================
# 19. DATA QUALITY
# ==========================================

st.divider()

st.subheader("🧹 Data Quality Overview")

quality_col1, quality_col2, quality_col3 = st.columns(3)

with quality_col1:
    st.metric(
        "Rows",
        f"{len(netflix_df):,}"
    )

with quality_col2:
    st.metric(
        "Columns",
        len(netflix_df.columns)
    )

with quality_col3:
    st.metric(
        "Duplicate Show IDs",
        int(netflix_df["show_id"].duplicated().sum())
    )

missing_data = pd.DataFrame({
    "Column": netflix_df.columns,
    "Data Type": netflix_df.dtypes.astype(str).values,
    "Missing Values": netflix_df.isna().sum().values,
    "Missing (%)": (
        netflix_df.isna().mean().values * 100
    ).round(2)
})

with st.expander("View column information and missing values"):

    st.dataframe(
        missing_data,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 20. DOWNLOAD FILTERED DATA
# ==========================================

st.divider()

st.subheader("📥 Download Filtered Data")

csv_data = filtered_df.to_csv(
    index=False
).encode("utf-8")

st.download_button(
    label="Download filtered dataset (CSV)",
    data=csv_data,
    file_name="netflix_filtered_data.csv",
    mime="text/csv"
)


# ==========================================
# 21. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <div style="
        text-align:center;
        color:#8490A5;
        padding:15px;
    ">
        <p><b>Netflix Analytics Dashboard</b></p>
        <p>Built with Python · Pandas · Streamlit · Plotly</p>
    </div>
    """,
    unsafe_allow_html=True
)
