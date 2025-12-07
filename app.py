import streamlit as st
import pickle
import pandas as pd
import requests

#  BASIC PAGE SETTINGS 

st.set_page_config(
    page_title="Movie Recommendation System",
    page_icon="🎬",
    layout="wide"
)

#  OMDb API SETUP 

API_KEY = "70c4887e"   

def get_poster(title: str) -> str:
    """
    Movie title se OMDb API call karke poster URL return karega.
    Agar poster na mile to ek dummy image dega.
    """
    try:
        url = f"http://www.omdbapi.com/?t={title}&apikey={API_KEY}"
        response = requests.get(url)
        data = response.json()

        poster = data.get("Poster")
        if poster and poster != "N/A":
            return poster
    except Exception:
        pass

    return "https://via.placeholder.com/300x450.png?text=No+Image"


#  LOAD PICKLE DATA 

movies = pickle.load(open('movies.pkl', 'rb'))
similarity = pickle.load(open('similarity.pkl', 'rb'))

# Ensure movies is a DataFrame
if not isinstance(movies, pd.DataFrame):
    movies = pd.DataFrame(movies)

#  RECOMMEND FUNCTION

def recommend(movie: str):
    """
    Input: movie title
    Output: (list of movie names, list of poster URLs)
    """
    movie = movie.lower()
    idx_list = movies[movies['title'].str.lower() == movie].index

    if len(idx_list) == 0:
        return [], []

    movie_index = idx_list[0]
    distances = similarity[movie_index]

    # (index, similarity_score) pairs -> sort desc -> skip same movie -> top 5
    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    names = []
    posters = []

    for idx, _ in movies_list:
        title = movies.iloc[idx].title
        names.append(title)
        posters.append(get_poster(title))

    return names, posters


#  SIMPLE STYLING

st.markdown("""
<style>
    .main {
        background-color: #111111;
    }
    h1, h2, h3, h4 {
        color: #ffffff;
    }
</style>
""", unsafe_allow_html=True)


# UI: TITLE 

st.title("🎬 Movie Recommendation System")


#UI: SEARCH BAR + FILTERED DROPDOWN 

search_query = st.text_input("Search movie name", placeholder="Type to search...")

if search_query:
    filtered = movies[movies['title'].str.contains(search_query, case=False, na=False)]
    options = filtered['title'].values

    if len(options) == 0:
        st.warning("No movie found with this name. Showing full list instead.")
        options = movies['title'].values
else:
    options = movies['title'].values

selected_movie_name = st.selectbox("Select a movie", options)


#  UI: SHOW RECOMMENDATIONS 

if st.button("Recommend"):
    names, posters = recommend(selected_movie_name)

    if not names:
        st.error("Could not find recommendations for this movie.")
    else:
        st.markdown("### 🎬 Recommended Movies:")
        cols = st.columns(5)

        for i in range(len(names)):
            with cols[i]:
                st.image(posters[i], caption=names[i], width=180)
