import requests
import streamlit as st
import urllib.parse
import base64
import ssl

DEFAULT_TMDB_KEY = "82654d9672337429e5086013bd7064d7"

def generate_fallback_poster(title: str, year: int = 0) -> str:
    """Generate a sleek Netflix-branded SVG poster Data URI."""
    title_text = str(title)[:26].replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    year_text = str(year) if year > 1900 else ""
    
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="500" height="750" viewBox="0 0 500 750">
      <defs>
        <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#1f0505"/>
          <stop offset="40%" stop-color="#141414"/>
          <stop offset="100%" stop-color="#0a0a0a"/>
        </linearGradient>
        <linearGradient id="redGrad" x1="0%" y1="0%" x2="100%" y2="0%">
          <stop offset="0%" stop-color="#E50914"/>
          <stop offset="100%" stop-color="#B20710"/>
        </linearGradient>
      </defs>
      <rect width="500" height="750" fill="url(#bgGrad)"/>
      <rect x="25" y="25" width="450" height="700" rx="16" fill="none" stroke="#E50914" stroke-width="2" opacity="0.3"/>
      <!-- Netflix Logo Badge -->
      <text x="250" y="200" font-family="'Inter', Arial, sans-serif" font-size="44" font-weight="900" fill="url(#redGrad)" text-anchor="middle" letter-spacing="-2">NETFLIX</text>
      <!-- Film Icon -->
      <circle cx="250" cy="330" r="45" fill="rgba(229,9,20,0.15)" stroke="#E50914" stroke-width="2"/>
      <text x="250" y="342" font-size="36" text-anchor="middle">🎬</text>
      <!-- Title -->
      <text x="250" y="450" font-family="'Inter', Arial, sans-serif" font-size="26" font-weight="800" fill="#FFFFFF" text-anchor="middle">{title_text}</text>
      <!-- Year -->
      <text x="250" y="490" font-family="'Inter', Arial, sans-serif" font-size="18" font-weight="600" fill="#E50914" text-anchor="middle">{year_text}</text>
      <rect x="180" y="520" width="140" height="3" fill="#E50914" rx="2"/>
    </svg>"""
    
    b64 = base64.b64encode(svg.encode("utf-8")).decode("utf-8")
    return f"data:image/svg+xml;base64,{b64}"

@st.cache_data(ttl=86400, show_spinner=False)
def fetch_poster(title: str, year: int = 0, tmdb_api_key: str = "") -> str:
    """
    Fetch movie/TV poster URL from TMDB API.
    Falls back to dynamic SVG poster Data URI if offline or not found.
    """
    key = tmdb_api_key.strip() if tmdb_api_key and tmdb_api_key.strip() else DEFAULT_TMDB_KEY
    clean_title = str(title).strip()

    if key:
        encoded_query = urllib.parse.quote(clean_title)
        url = f"https://api.themoviedb.org/3/search/multi?api_key={key}&query={encoded_query}"
        if year > 1900:
            url += f"&year={year}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "application/json"
        }

        try:
            # Create session with loose SSL for corporate/Windows environment compatibility
            session = requests.Session()
            session.verify = False
            requests.packages.urllib3.disable_warnings()
            r = session.get(url, headers=headers, timeout=3)
            if r.status_code == 200:
                results = r.json().get("results", [])
                for res in results:
                    poster_path = res.get("poster_path")
                    if poster_path:
                        return f"https://image.tmdb.org/t/p/w500{poster_path}"
        except Exception:
            pass

    return generate_fallback_poster(clean_title, year)
