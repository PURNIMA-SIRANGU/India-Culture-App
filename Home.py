import streamlit as st
import pandas as pd
import pydeck as pdk
from urllib.error import URLError
import itertools # Still imported, but we primarily use standard list manipulation now

# --- 1. Define the Data (12 Jyotirlingas) ---
@st.cache_data
def load_jyotirlinga_data() -> pd.DataFrame:
    """Loads the names and coordinates of the 12 Jyotirlingas into a DataFrame."""
    data = [
        {"name": "Somnath", "lat": 20.8880, "lon": 70.4051, "state": "Gujarat"},
        {"name": "Mallikarjuna", "lat": 16.7329, "lon": 78.8700, "state": "Andhra Pradesh"},
        {"name": "Mahakaleshwar", "lat": 23.1815, "lon": 75.7751, "state": "Madhya Pradesh"},
        {"name": "Omkareshwar", "lat": 22.2567, "lon": 76.6548, "state": "Madhya Pradesh"},
        {"name": "Kedarnath", "lat": 30.7352, "lon": 79.0669, "state": "Uttarakhand"},
        {"name": "Bhimashankar", "lat": 19.0660, "lon": 73.5395, "state": "Maharashtra"},
        {"name": "Kashi Vishwanath", "lat": 25.3089, "lon": 83.0102, "state": "Uttar Pradesh"},
        {"name": "Trimbakeshwar", "lat": 19.9347, "lon": 73.4763, "state": "Maharashtra"},
        {"name": "Vaidyanath (Deoghar)", "lat": 24.5100, "lon": 86.6970, "state": "Jharkhand"},
        {"name": "Nageshwar", "lat": 22.4905, "lon": 68.9145, "state": "Gujarat"},
        {"name": "Rameshwaram", "lat": 9.2881, "lon": 79.3175, "state": "Tamil Nadu"},
        {"name": "Grishneshwar", "lat": 19.9291, "lon": 75.1907, "state": "Maharashtra"}
    ]
    df = pd.DataFrame(data)
    return df

# --- 2. Pydeck Layer Definition ---
try:
    jyotirlinga_df = load_jyotirlinga_data()
    
    # CORRECTED CODE FOR ARCLAYER DATA GENERATION
    arc_data_list = []
    
    # Convert the DataFrame tuples into a simple list of records for easier manipulation
    records = list(jyotirlinga_df.itertuples())
    
    # Create the 'source' list (all points)
    source_records = records
    
    # Create the 'target' list (all points, shifted by one, with the first record appended at the end)
    target_records = records[1:] + records[:1] 

    # Zip the source and target records to create the pairs
    for source, target in zip(source_records, target_records):
        arc_data_list.append({
            'source_lon': source.lon, 
            'source_lat': source.lat, 
            'target_lon': target.lon, 
            'target_lat': target.lat,
        })
            
    arc_df = pd.DataFrame(arc_data_list)
    # END OF CORRECTED CODE

    all_layers = {
        # **NEW: ArcLayer for connecting lines (HIGHLIGHTED WHITE)**
        "Pilgrimage Circuit": pdk.Layer(
            "ArcLayer",
            data=arc_df,
            get_source_position=["source_lon", "source_lat"],
            get_target_position=["target_lon", "target_lat"],
            get_width=3, 
            get_source_color=[255, 255, 255, 255], 
            get_target_color=[255, 255, 255, 255], 
            auto_highlight=True,
            highlight_color=[255, 0, 0, 255],
        ),
        
        # **UPDATED: ScatterplotLayer (HIGHLIGHTED RED/ORANGE DOTS)**
        "Jyotirlinga Locations": pdk.Layer(
            "ScatterplotLayer",
            data=jyotirlinga_df,
            get_position=["lon", "lat"],
            get_color=[255, 69, 0, 255], 
            get_radius=8000,              
            radius_scale=1,
            pickable=True,
        ),
        
        # **UPDATED: TextLayer (HIGHLIGHTED YELLOW TEXT)**
        "Shrine Names": pdk.Layer(
            "TextLayer",
            data=jyotirlinga_df,
            get_position=["lon", "lat"],
            get_text="name",
            get_color=[255, 255, 0, 255], 
            get_background_color=[0, 0, 0, 180], 
            get_size=18, 
            get_alignment_baseline="'center'",
            get_pixel_offset=[0, 20],
        ),
    }

    st.header("🕉️ Dwadash Jyotirlinga Map of India")
    st.markdown("A visual journey connecting the **12 sacred Jyotirlingas**.")

    # --- 3. Sidebar Checkboxes for Layer Selection ---
    st.sidebar.subheader("Map Layers")
    selected_layers = [
        layer
        for layer_name, layer in all_layers.items()
        if st.sidebar.checkbox(layer_name, True)
    ]

    # --- 4. Render the Map ---
    if selected_layers:
        initial_lat = 22.0
        initial_lon = 78.0
        
        st.pydeck_chart(
            pdk.Deck(
                map_style=pdk.map_styles.ROAD, 
                initial_view_state={
                    "latitude": initial_lat,
                    "longitude": initial_lon,
                    "zoom": 4, 
                    "pitch": 0,
                },
                layers=selected_layers,
                tooltip={
                    "html": "<b>{name}</b><br/>{state}",
                    "style": {"color": "black"}
                }
            )
        )
    else:
        st.error("Please select at least one layer to display the map.")
        
except URLError as e:
    st.error(
        f"""
        **Application Error.**
        Connection error: {e.reason}
        """
    )