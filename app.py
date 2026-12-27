from html import escape

import requests
import streamlit as st

from cafes import AREAS, find_cafes

st.set_page_config(page_title="Jaipur Cafe Finder", page_icon="☕", layout="centered")

# CSS controls the looks
st.markdown("""
<style>
.stApp {background: linear-gradient(160deg, #fff1ec, #f8c9c0);}
header[data-testid="stHeader"] {background: transparent;}
.hero {text-align: center; padding: 2.5rem 1rem; border-radius: 180px 180px 20px 20px;
       background: #a63d52; margin-bottom: 1.5rem;}
.hero h1 {color: #fff; margin: 0;}
.hero p {color: #ffe3dc; margin: 0;}
.grid {display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 1rem;}
.card {background: #fffaf8; color: #4a1f2a; text-align: center; padding: 2rem 1rem 1rem;
       border-radius: 100px 100px 16px 16px; border: 2px solid #e59a93;
       animation: rise .6s ease both; transition: transform .2s, box-shadow .2s;}
.card:hover {transform: translateY(-8px); box-shadow: 0 12px 24px #a63d5240;}
.card h4 {color: #a63d52; margin: 0; padding: 0;}
.card a {display: inline-block; margin-top: .5rem; padding: .3rem 1rem;
         background: #a63d52; color: #fff !important; border-radius: 20px; text-decoration: none;}
@keyframes rise {from {opacity: 0; translate: 0 20px;} to {opacity: 1; translate: 0 0;}}
</style>
<div class="hero"><h1>Jaipur Cafe Finder</h1><p>Your next coffee in the Pink City</p></div>
""", unsafe_allow_html=True)

area = st.selectbox("Where are you?", list(AREAS))
radius_km = st.slider("Search within (km)", 0.5, 5.0, 2.0, 0.5)
search = st.text_input("Filter by name (optional)")


@st.cache_data(ttl=3600)  # remember results for an hour
def load(lat, lon, radius_m):
    return find_cafes(lat, lon, radius_m)


lat, lon = AREAS[area]
try:
    with st.spinner("Looking for cafes..."):
        cafes = load(lat, lon, int(radius_km * 1000))
except requests.RequestException:
    st.error("The map service didn't respond. Wait a minute, then reload.")
    st.stop()

cafes = [c for c in cafes if search.lower() in c["name"].lower()]
cafes = [c for c in cafes if "parking" not in c["name"].lower()]

if not cafes:
    st.info("No cafes found. Try a bigger distance or clear the name filter.")
    st.stop()

st.subheader(f"{len(cafes)} cafes near {area}")

cards = ""
for c in cafes:
    link = f"https://www.google.com/maps/search/?api=1&query={c['lat']},{c['lon']}"
    cards += (
        f'<div class="card"><h4>{escape(c["name"])}</h4>'
        f'<div>{c["distance_km"]} km away</div>'
        f'<a href="{link}" target="_blank">Open map</a></div>'
    )
st.markdown(f'<div class="grid">{cards}</div>', unsafe_allow_html=True)

st.write("")
st.map(cafes, latitude="lat", longitude="lon", color="#a63d52")
st.caption("Cafe data © OpenStreetMap contributors")
