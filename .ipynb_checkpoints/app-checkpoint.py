import streamlit as st

# 1. Page Configuration (This must be the very first Streamlit command)
st.set_page_config(
    page_title="Netflix Recommender", 
    page_icon="🍿", 
    layout="wide"
)

# 2. Initialize Session State
# We initialize the wishlist here so it is globally available across all pages
if 'wishlist' not in st.session_state:
    st.session_state.wishlist = []

# 3. Home Page UI Content
st.title("🍿 Welcome to the Netflix Recommender!")
st.write("### Find your next favorite movie or TV show.")

st.markdown("""
Welcome to the ultimate content discovery tool! 

**Use the sidebar on the left to navigate through the app:**
*   🎥 **Recommender:** Search for a title and get AI-powered recommendations.
*   📊 **Wishlist Dashboard:** View your saved titles and export your list to CSV or PDF.
*   📈 **Data Insights:** Explore visual trends and statistics about the Netflix dataset.
*   💡 **About:** Learn more about the tech stack and features of this project.
""")

# 4. Display a banner image
st.image("https://images.unsplash.com/photo-1522869635100-9f4c5e86aa37?ixlib=rb-4.0.3&auto=format&fit=crop&w=1000&q=80", width='stretch')