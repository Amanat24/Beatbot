import pickle
import streamlit as st
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import pandas as pd

# Page config MUST be the first Streamlit command
st.set_page_config(
    page_title="BeatBot - Music Recommender", 
    page_icon="🎵", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Spotify API credentials - Updated with your credentials
CLIENT_ID = "52256d479f834bc298ee8e3e16e9148f"
CLIENT_SECRET = "c9572cb3a3af429883c8cfea32457031"

# Custom CSS for dark theme and modern styling
def inject_custom_css():
    st.markdown("""
    <style>
    /* Main theme colors */
    :root {
        --primary: #1DB954;
        --secondary: #191414;
        --accent: #1ED760;
        --dark: #121212;
        --light: #FFFFFF;
        --gray: #B3B3B3;
    }
    
    /* Main container */
    .main {
        background-color: var(--dark);
        color: var(--light);
    }
    
    /* Headers */
    h1, h2, h3, h4, h5, h6 {
        color: var(--light) !important;
        font-weight: 700 !important;
    }
    
    /* Sidebar */
    .css-1d391kg, .css-1lcbmhc {
        background-color: var(--secondary) !important;
    }
    
    /* Select box styling */
    .stSelectbox > div > div {
        background-color: var(--secondary) !important;
        border: 2px solid var(--primary) !important;
        border-radius: 10px !important;
        color: var(--light) !important;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(135deg, var(--primary), var(--accent)) !important;
        color: var(--light) !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 12px 30px !important;
        font-weight: 600 !important;
        font-size: 16px !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(29, 185, 84, 0.3) !important;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(29, 185, 84, 0.4) !important;
    }
    
    /* Success messages */
    .stAlert > div {
        background-color: rgba(29, 185, 84, 0.1) !important;
        border: 1px solid var(--primary) !important;
        border-radius: 10px !important;
        color: var(--light) !important;
    }
    
    /* Cards for recommendations */
    .recommendation-card {
        background: linear-gradient(135deg, var(--secondary), #2a2a2a) !important;
        border-radius: 15px !important;
        padding: 20px !important;
        margin: 10px 0 !important;
        border: 1px solid #333 !important;
        transition: transform 0.3s ease !important;
    }
    
    .recommendation-card:hover {
        transform: translateY(-5px) !important;
        border-color: var(--primary) !important;
    }
    
    /* Images */
    .stImage > img {
        border-radius: 15px !important;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3) !important;
        transition: transform 0.3s ease !important;
    }
    
    .stImage > img:hover {
        transform: scale(1.05) !important;
    }
    
    /* Metrics and stats */
    .stMetric {
        background: var(--secondary) !important;
        border-radius: 10px !important;
        padding: 15px !important;
        border: 1px solid #333 !important;
    }
    
    /* Divider */
    hr {
        border-color: #333 !important;
        margin: 2rem 0 !important;
    }
    
    /* Footer */
    .footer {
        text-align: center !important;
        padding: 2rem 0 !important;
        color: var(--gray) !important;
        font-size: 0.9rem !important;
    }
    
    /* Loading spinner */
    .stSpinner > div {
        border-color: var(--primary) !important;
    }
    
    /* Custom badge */
    .badge {
        background: var(--primary) !important;
        color: var(--light) !important;
        padding: 4px 12px !important;
        border-radius: 20px !important;
        font-size: 0.8rem !important;
        font-weight: 600 !important;
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize the Spotify client
@st.cache_resource
def init_spotify_client():
    try:
        client_credentials_manager = SpotifyClientCredentials(
            client_id=CLIENT_ID, 
            client_secret=CLIENT_SECRET
        )
        return spotipy.Spotify(client_credentials_manager=client_credentials_manager)
    except Exception as e:
        st.error(f"Error initializing Spotify client: {e}")
        return None

def get_song_album_cover_url(song_name, artist_name):
    """Get album cover URL from Spotify API"""
    try:
        sp = init_spotify_client()
        if sp is None:
            return "https://images.unsplash.com/photo-1571330735066-03aaa9429d89?w=300&h=300&fit=crop"
            
        search_query = f"track:{song_name} artist:{artist_name}"
        results = sp.search(q=search_query, type="track", limit=1)
        
        if results and results["tracks"]["items"]:
            track = results["tracks"]["items"][0]
            album_cover_url = track["album"]["images"][0]["url"]
            return album_cover_url
        else:
            return "https://images.unsplash.com/photo-1571330735066-03aaa9429d89?w=300&h=300&fit=crop"
    except Exception as e:
        return "https://images.unsplash.com/photo-1571330735066-03aaa9429d89?w=300&h=300&fit=crop"

def recommend(song):
    """Get song recommendations"""
    try:
        index = music[music['song'] == song].index[0]
        distances = sorted(list(enumerate(similarity[index])), reverse=True, key=lambda x: x[1])
        
        recommended_music_names = []
        recommended_music_posters = []
        
        for i in distances[1:6]:  # Get top 5 recommendations
            artist = music.iloc[i[0]].artist
            song_name = music.iloc[i[0]].song
            
            recommended_music_posters.append(get_song_album_cover_url(song_name, artist))
            recommended_music_names.append(song_name)
        
        return recommended_music_names, recommended_music_posters
    except IndexError:
        return [], []
    except Exception as e:
        return [], []

# Main Streamlit app
def main():
    # Inject custom CSS
    inject_custom_css()
    
    # Header with gradient
    st.markdown("""
    <div style='background: linear-gradient(135deg, #1DB954, #191414); padding: 2rem; border-radius: 0 0 20px 20px; margin-bottom: 2rem;'>
        <h1 style='color: white; text-align: center; margin: 0; font-size: 3rem;'>🎵 BeatBot</h1>
        <p style='color: white; text-align: center; margin: 0; font-size: 1.2rem; opacity: 0.9;'>Discover Your Next Favorite Song</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Load data
    try:
        global music, similarity
        with open('df.pkl', 'rb') as f:
            music = pickle.load(f)
        with open('similarity.pkl', 'rb') as f:
            similarity = pickle.load(f)
        
        # Sidebar with stats
        with st.sidebar:
            st.markdown("### 🎯 Dashboard")
            st.markdown("---")
            
            # Stats cards
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Songs", f"{len(music):,}")
            with col2:
                st.metric("Unique Artists", music['artist'].nunique())
            
            st.markdown("---")
            st.markdown("### ℹ️ How It Works")
            st.markdown("""
            1. **Select** a song you like
            2. **Click** Get Recommendations
            3. **Discover** new music!
            
            Powered by machine learning and Spotify API.
            """)
            
    except FileNotFoundError:
        st.error("❌ Model files not found. Please run model_training.py first.")
        return
    except Exception as e:
        st.error(f"❌ Error loading model: {e}")
        return
    
    # Main content area
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("### 🎤 Choose Your Song")
        music_list = music['song'].values
        selected_song = st.selectbox(
            "Select from dropdown:",
            music_list,
            index=0
        )
        
        # Selected song info card
        if selected_song:
            song_info = music[music['song'] == selected_song].iloc[0]
            st.markdown(f"""
            <div class='recommendation-card'>
                <h4>🎵 Currently Selected</h4>
                <h3>{selected_song}</h3>
                <p>by <strong>{song_info['artist']}</strong></p>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 🚀 Ready to Explore?")
        
        if st.button('🎯 Get Music Recommendations', use_container_width=True):
            with st.spinner('🎧 Analyzing your music taste...'):
                recommended_music_names, recommended_music_posters = recommend(selected_song)
            
            if recommended_music_names:
                st.balloons()
                st.markdown("""
                <div style='text-align: center; margin: 2rem 0;'>
                    <h2>🎉 Your Personalized Recommendations</h2>
                    <p>Based on your selection, here are songs you might love!</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Display recommendations in a grid
                cols = st.columns(5)
                
                for i, (col, name, poster) in enumerate(zip(cols, recommended_music_names, recommended_music_posters)):
                    with col:
                        st.markdown(f"""
                        <div style='text-align: center; margin-bottom: 10px;'>
                            <span class='badge'>#{i+1}</span>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        st.image(poster, use_column_width=True)
                        
                        # Song info
                        rec_artist = music[music['song'] == name].iloc[0]['artist']
                        st.markdown(f"""
                        <div style='text-align: center; margin-top: 10px;'>
                            <h4>{name}</h4>
                            <p style='color: #B3B3B3; font-size: 0.9rem;'>by {rec_artist}</p>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.warning("""
                **⚠️ No recommendations found** 
                
                Try selecting a different song or check if the song exists in our database.
                """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div class='footer'>
        <p>
            Built with ❤️ using <strong>Streamlit</strong> • Powered by <strong>Spotify API</strong> • 
            Styled with <strong>Custom CSS</strong>
        </p>
        <p style='font-size: 0.8rem; color: #666;'>
            BeatBot Music Recommendation System • Discover your next favorite track
        </p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()