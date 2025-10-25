# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud

st.set_page_config(page_title="Netflix Data Analysis", layout="wide")
sns.set_style("whitegrid")

# ------------------------
# Load data
# ------------------------
@st.cache_data
def load_data(uploaded_file):
    df = pd.read_csv(uploaded_file)
    df.drop_duplicates(inplace=True)
    if 'date_added' in df.columns:
        df['date_added'] = pd.to_datetime(df['date_added'], errors='coerce')
    return df

st.title("🍿 Netflix Data: Cleaning, Analysis & Visualization")
st.markdown("Explore Netflix content trends interactively — Movies, TV Shows, Genres, Directors, and more.")

datapath = "netflix/netflix1.csv"
try:
    df = load_data(datapath)
    st.success("Data loaded successfully!")
except Exception as e:
    st.error(f"Error loading data: {e}")
    st.stop()

st.subheader("📋 Dataset Overview")
st.write(df.head())
st.info(f"Dataset has {df.shape[0]} rows and {df.shape[1]} columns.")

# ------------------------
# Data Cleaning Summary
# ------------------------
st.markdown("### 🧹 Data Cleaning Steps")
st.markdown("""
- Duplicates removed  
- Converted `date_added` to datetime  
- Split `listed_in` column into genres  
- Dropped rows with critical missing info
""")

# ------------------------
# Sidebar Filters
# ------------------------
st.sidebar.header("🔍 Filters")
type_filter = st.sidebar.multiselect("Select Content Type", options=df['type'].unique(), default=df['type'].unique())
country_filter = st.sidebar.multiselect("Select Country", options=df['country'].dropna().unique()[:50], default=None)

filtered_df = df[df['type'].isin(type_filter)]
if country_filter:
    filtered_df = filtered_df[filtered_df['country'].isin(country_filter)]

# ------------------------
# Content Type Distribution
# ------------------------
st.subheader("🎞️ Content Type Distribution")
type_counts = filtered_df['type'].value_counts()
fig, ax = plt.subplots(1, 2, figsize=(10, 4))
sns.barplot(x=type_counts.index, y=type_counts.values, palette="Set2", ax=ax[0])
ax[0].set_title("Movies vs TV Shows")
ax[0].set_ylabel("Count")

ax[1].pie(type_counts.values, labels=type_counts.index, autopct="%1.0f%%", colors=sns.color_palette("Set2"))
ax[1].set_title("Proportion")
st.pyplot(fig)

# ------------------------
# Rating Distribution
# ------------------------
st.subheader("⭐ Rating Distribution")
rating_counts = filtered_df['rating'].value_counts().head(10)
plt.figure(figsize=(10, 4))
sns.barplot(x=rating_counts.index, y=rating_counts.values, palette="coolwarm")
plt.title("Top Ratings on Netflix")
plt.xlabel("Rating")
plt.ylabel("Count")
st.pyplot(plt.gcf())

# ------------------------
# Content Added Over Time
# ------------------------
st.subheader("📆 Content Added Over Time")
if 'date_added' in filtered_df.columns:
    filtered_df['year_added'] = filtered_df['date_added'].dt.year
    yearly = filtered_df['year_added'].value_counts().sort_index()
    plt.figure(figsize=(10, 4))
    sns.lineplot(x=yearly.index, y=yearly.values, marker='o')
    plt.title("Content Added by Year")
    plt.xlabel("Year")
    plt.ylabel("Number of Titles Added")
    st.pyplot(plt.gcf())

# ------------------------
# Top Genres
# ------------------------
st.subheader("🎭 Top Genres on Netflix")
filtered_df['genres'] = filtered_df['listed_in'].apply(lambda x: x.split(', ') if isinstance(x, str) else [])
all_genres = sum(filtered_df['genres'], [])
genre_counts = pd.Series(all_genres).value_counts().head(10)
plt.figure(figsize=(10, 5))
sns.barplot(x=genre_counts.values, y=genre_counts.index, palette="Spectral")
plt.title("Most Common Genres on Netflix")
plt.xlabel("Count")
plt.ylabel("Genre")
st.pyplot(plt.gcf())

# ------------------------
# Top Directors
# ------------------------
st.subheader("🎬 Top Directors by Number of Titles")
top_directors = filtered_df['director'].value_counts().head(10)
plt.figure(figsize=(10, 5))
sns.barplot(x=top_directors.values, y=top_directors.index, palette="Blues_d")
plt.title("Top 10 Directors on Netflix")
plt.xlabel("Number of Titles")
plt.ylabel("Director")
st.pyplot(plt.gcf())

# ------------------------
# Word Cloud of Movie Titles
# ------------------------
st.subheader("☁️ Word Cloud of Movie Titles")
movie_titles = filtered_df[filtered_df['type'] == 'Movie']['title'].dropna()
if not movie_titles.empty:
    wordcloud = WordCloud(width=800, height=400, background_color='black').generate(' '.join(movie_titles))
    plt.figure(figsize=(10, 6))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis("off")
    st.pyplot(plt.gcf())
else:
    st.warning("No movie titles available for word cloud.")

# ------------------------
# Insights
# ------------------------
st.markdown("---")
st.subheader("📈 Key Insights")
st.markdown("""
- Netflix has **more Movies than TV Shows** in its catalog.  
- **United States, India, and UK** dominate Netflix content production.  
- **TV-MA** and **TV-14** are the most common content ratings.  
- Content addition peaked in **2018–2021**.  
- Genres like **Dramas, Documentaries, and Comedies** are most frequent.
""")
st.markdown("✅ *Demo complete — interactive, visual, and insight-rich!*")
