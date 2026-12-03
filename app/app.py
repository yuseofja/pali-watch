# -*- coding: utf-8 -*-
"""
Created on Mon Nov 30 21:48:03 2026

@author: youse
"""

import folium
import streamlit as st 
from streamlit_folium import st_folium

from config import MAP_CENTER, MAP_ZOOM, DISPLACEMENT_CLASS_COLORS
from ui_components import build_map, render_sidebar
from data_loader import load_displacement_layer


#####################
# APP HEADER & STYLES
#####################

st.set_page_config(
    page_title="Pali Watch | راصد فلسطين",
    page_icon="🗺️",
    layout="wide",
    menu_items={
        "About": "Pali Watch tracks displacement trends across West Bank governorates "
                 "using open humanitarian data (HDX).",
    },
)

#TODO: If the css keeps growing, move it into app/style.css and load it with:
#from pathlib import Path
#css = (Path(__file__).parent / "style.css").read_text()
#st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

PAGE_CSS = """
<style>
  @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Inter:wght@400;500;600&display=swap');

  :root {
    --accent: #d73027;                      /* matches your High+Accelerating red */
    --panel: rgba(255, 255, 255, 0.04);
    --border: rgba(255, 255, 255, 0.09);
    --text-muted: #9ca3af;
    --radius: 12px;
  }

  /* Base typography */
  html, body, .stApp, [class*="css"] {font-family: 'Inter', system-ui, sans-serif;}

  /* Layout */
  .block-container {padding-top: 4rem; padding-bottom: 3rem; max-width: 1200px;}

  /* Background */
  .stApp {
    background: radial-gradient(ellipse at top, #2a2a2f 0%, #141416 45%, #08080a 100%);
    background-attachment: fixed;
  }
  header[data-testid="stHeader"] {background: transparent;}
  #MainMenu, footer {visibility: hidden;}

  /* Sidebar */
  section[data-testid="stSidebar"] > div {
    background: linear-gradient(180deg, #1e2024 0%, #121316 100%);
  }
  section[data-testid="stSidebar"] {border-right: 1px solid var(--border);}
  section[data-testid="stSidebar"] h2 {
    font-size: 0.8rem; font-weight: 600; letter-spacing: 0.12em;
    text-transform: uppercase; color: var(--text-muted);
  }

  /* Title block */
  .pw-eyebrow {
    font-size: 0.75rem; font-weight: 600; letter-spacing: 0.18em;
    text-transform: uppercase; color: var(--accent); margin-bottom: 0.4rem;
  }
  .pw-title {
    font-family: 'Fraunces', Georgia, serif;
    font-size: 2.8rem; font-weight: 700; letter-spacing: -0.5px;
    line-height: 1.1; margin-bottom: 0.3rem;
  }
  .pw-sub {color: var(--text-muted); font-size: 1.05rem; margin-top: 0;}
  .pw-rule {
    width: 56px; height: 3px; background: var(--accent);
    border-radius: 2px; margin: 1.1rem 0 1.6rem 0;
  }

  /* Map: rounded, bordered, soft shadow */
  iframe[title="streamlit_folium.st_folium"] {
    border: 1px solid var(--border);
    border-radius: var(--radius);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.45);
  }

  /* Subheaders and dividers */
  h2, h3 {font-family: 'Fraunces', Georgia, serif; letter-spacing: -0.2px;}
  hr {border-color: var(--border) !important;}

  /* Expanders as quiet panels */
  details {
    background: var(--panel); border: 1px solid var(--border) !important;
    border-radius: var(--radius) !important;
  }

  /* Metric cards (if you add the summary row) */
  div[data-testid="stMetric"] {
    background: var(--panel); border: 1px solid var(--border);
    border-radius: var(--radius); padding: 0.9rem 1.1rem;
  }
  div[data-testid="stMetricLabel"] {color: var(--text-muted);}

  /* Gentle fade-in on load */
  .block-container {animation: pw-fade 0.5s ease-out;}
  @keyframes pw-fade {from {opacity: 0; transform: translateY(6px);} to {opacity: 1; transform: none;}}
</style>

<div class="pw-eyebrow">Humanitarian Monitoring</div>
<div class="pw-title">Pali Watch | راصد فلسطين</div>
<div class="pw-sub">Decision support for aid efforts in the West Bank</div>
<div class="pw-rule"></div>
"""

st.markdown(PAGE_CSS, unsafe_allow_html=True)

# this css code is injected into the tooltip in the next section after the map is instantiated
TOOLTIP_CSS = """
<style>
  .leaflet-tooltip {
    font-family: Inter, system-ui, sans-serif;
    font-size: clamp(11px, 1.3vw, 15px);   /* scales with map width, within limits */
    line-height: 1.4;
    padding: 0.5em 0.75em;
    max-width: 38vw;                        /* never wider than ~40% of the map */
    white-space: normal;                    /* allow wrapping on narrow maps */
    border-radius: 8px;
    border: 1px solid rgba(0, 0, 0, 0.15);
    box-shadow: 0 4px 14px rgba(0, 0, 0, 0.25);
  }
  .leaflet-tooltip table {border-collapse: collapse;}
  .leaflet-tooltip th {text-align: left; padding-right: 0.8em; font-weight: 600;}
</style>
"""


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
folium_map.get_root().header.add_child(folium.Element(TOOLTIP_CSS))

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