# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 21:48:03 2026

@author: youse
"""

import streamlit as st 
from streamlit_folium import st_folium

from config import MAP_CENTER, MAP_ZOOM, DISPLACEMENT_CLASS_COLORS
from ui_components import build_map, render_sidebar
from geo_loader import load_displacement_layer


############
# APP HEADER 
############

st.set_page_config(
    page_title="Pali Watch",
    page_icon="🗺️",
    layout="wide",
    menu_items={
        "About": "Pali Watch tracks displacement trends across West Bank governorates "
                 "using open humanitarian data (HDX).",
    },
)

# Tighten the default top padding and style the title block
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&display=swap');

      .block-container {padding-top: 4rem; padding-bottom: 2rem; max-width: 1200px;}
      .pw-title {
        font-family: 'Fraunces', Georgia, serif;
        font-size: 2.8rem; font-weight: 700; letter-spacing: -0.5px;
        line-height: 1.1; margin-bottom: 0.2rem;
      }
      .pw-sub {color: #6b7280; font-size: 1.1rem; margin-top: 0; letter-spacing: 0.1px;}
    </style>
    <div class="pw-title">Pali Watch</div>
    <div class="pw-sub">Displacement monitoring in the West Bank </div>
    """,
    unsafe_allow_html=True,
)
st.divider()


#################
# LOAD COMPONENTS
#################

active_layers = render_sidebar()

# load data
try:
    data = {"displacement": load_displacement_layer()}
except (FileNotFoundError, ValueError) as err:
    st.error(str(err))
    st.stop()
    
folium_map = build_map(active_layers, data)

# TODO: finish this when plotting functionality has been stubbed out
#if "displacement" in active_layers:
#    st.subheader("Displaced persons by governorate")
#    st.plotly_chart(render_displacement_chart())


##########
# APP BODY
##########

map_col, about_col = st.columns([3, 2], gap="large")

with map_col:
    # returned_objects below prevents zoom/pan from re-running the whole script
    st_folium(folium_map, height=600, use_container_width=True, returned_objects=[])

with about_col:
    st.subheader("About this map")
    st.markdown(
        "Pali Watch shows **where displacement is occurring** across West Bank governorates "
        "and **where the situation is getting worse**. "
    )

    st.markdown("**How to read the map**")
    st.caption("Each governorate is colored by its displacement state: level of displacement combined with its recent trend.")

    # TODO: write one plain-language definition per state (keys must match config)
    definitions = {
        "High+Accelerating": "TODO: high displacement and rising faster than its 12-month baseline.",
        "High+Stable":       "TODO: high displacement, no sign of acceleration.",
        "Low+Accelerating":  "TODO: lower displacement, but rising.",
        "Stable":            "TODO: lower displacement, steady or falling.",
    }
    for state, color in DISPLACEMENT_CLASS_COLORS.items():
        st.markdown(
            f"<span style='display:inline-block;width:12px;height:12px;border-radius:2px;"
            f"background:{color};margin-right:8px;'></span>**{state}**  \n"
            f"<span style='color:#6b7280;font-size:0.9rem;'>{definitions.get(state, '')}</span>",
            unsafe_allow_html=True,
        )

    with st.expander("Methodology"):
        st.markdown(
            "- **Level:** TODO (e.g. people displaced in the last 12 months, relative to other governorates)\n"
            "- **Trend:** TODO (e.g. recent 3-month rate compared with the prior 9-month rate)\n"
            "- **Update frequency:** TODO"
        )

    with st.expander("Data sources & limitations"):
        st.markdown(
            "- **Source:** TODO (dataset name, publisher, link)\n"
            "- **Coverage:** TODO (period covered, date of last update)\n"
            "- **Limitations:** TODO (e.g. reporting lags, undercounting, governorate-level only)"
        )