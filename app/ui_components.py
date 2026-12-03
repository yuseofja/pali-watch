# -*- coding: utf-8 -*-
"""
Helper functions for assembling the various application components (e.g. map, sidebar, charts)

Created on Sun Nov 29 17:29:06 2026

@author: yuseofj
"""

import folium
import pandas as pd
import streamlit as st
import plotly.express as px

from layers.displacement import add_displacement_layer
from config import MAP_CENTER, MAP_TILES, MAP_ZOOM, LAYERS, CURRENT_SPRINT


#############
# MAP BUILDER
#############

LAYER_BUILDERS = {
    "displacement": add_displacement_layer,
}


def build_map(active_layers, data):
    """"
    Instantiate a new folium map object and load into it the data from each individual layer.

    active_layers: list of layer keys from the sidebar (keys of config.LAYERS)
    data: dict of layer key -> loaded data, e.g. {'displacement': gdf}
    """
    
    # folium_map = folium.Map(location=MAP_CENTER, zoom_start=MAP_ZOOM, tiles=MAP_TILES)
    
    folium_map = folium.Map(
        location=MAP_CENTER, zoom_start=MAP_ZOOM, tiles=MAP_TILES,
        min_zoom=7,
        max_zoom=12,
        max_bounds=True,
        min_lat=30.8, max_lat=33.6, min_lon=33.9, max_lon=36.2,
    )
    
    # this loops through all of the active layers (i.e. checked in folium) and 
    # uses the LAYER_BUILDERS dict from config.py to determine which layer building
    # function to use (e.g. the "displacement" layer requires the "add_displacement_layer"
    # function, which is defined in layers/displacement.py)
    for key in active_layers:
        builder = LAYER_BUILDERS.get(key)
        layer_data = data.get(key) 
        if builder is None or layer_data is None:
            continue # meaning layer not built out yet and/or data isn't loaded
        builder(folium_map, layer_data)
        
    folium.LayerControl(collapsed=False).add_to(folium_map)
    return folium_map


#########
# SIDEBAR
#########


def render_sidebar():
    """Create sidebar, populate options, return checked boxes"""
    
    st.sidebar.header("Map Layers")
    active = []
    for key, cfg in LAYERS.items():
        under_construction = cfg["sprint"] > CURRENT_SPRINT # these will be greyed out
        label = cfg["label"] + ("\n\n🚧 Under Construction 🚧" if under_construction else "")
        checked = st.sidebar.checkbox(
            label,
            value=cfg["default_on"],
            disabled=under_construction,
            key=f"layer_{key}"
        )
        if checked and not under_construction:
            active.append(key)
    
    return active


########
# CHARTS
########


''' TODO: COME BACK TO THIS!
def render_displacement_chart(gdf):
'''

