# -*- coding: utf-8 -*-
"""
Creates the displacement layer in the streamlit app. First prepares the displacement 
data from the analysis pipeline, then creates a new folium map layer and corresponding legend
into which the prepared displacement data is loaded.

Created on Mon Nov 30 01:46:28 2026

@author: yuseofj
"""

import folium
import numpy as np
import pandas as pd
from config import DISPLACEMENT_CLASS_COLORS, LAYERS, NO_DATA_COLOR

DISPLACEMENT_CLASS_COL = "displacement_state"
TOOLTIP_FIELDS = ['adm2_name', 'displaced_per_month_last_3_months']
TOOLTIP_ALIASES =  ['Governorate', 'Recent Displacement Rate (per month)']


def prepare_tooltip_data(gdf):
    """Format columns from displacement gdf that will be used in the tooltip"""

    # keep the class column too: the style function needs it to pick each governorate's color
    keep = list(dict.fromkeys([DISPLACEMENT_CLASS_COL, *TOOLTIP_FIELDS, "geometry"]))
    out = gdf[keep].copy()

    # cast str columns as str type, replace any nan with "n/a"
    for col in ["adm2_name"]:
        out[col] = out[col].astype("object").where(out[col].notna(), 'n/a').astype(str)

    # cast numeric columns to numeric type with one decimal place, replace any nan with "n/a"
    for col in ['displaced_per_month_last_3_months']:
        out[col] = (
            pd.to_numeric(out[col], errors='coerce')
            .map(lambda x: f"{x:+.1f}" if np.isfinite(x) else "n/a")
        )

    return out


def add_legend(folium_map):
    """Add legend for the 4 state displacement classification metric, format in html"""
    
    rows = "".join(
        f'<div><span style="display:inline-block;width:12px;height:12px;'
        f'background:{color};margin-right:6px;border:1px solid #888;"></span>{state}</div>'
        for state, color in {**DISPLACEMENT_CLASS_COLORS, "No data": NO_DATA_COLOR}.items()
    )
    html = (
        '<div style="position:fixed;bottom:30px;right:10px;z-index:9999;background:#fff;'
        'color:#222;padding:8px 10px;border:1px solid #bbb;border-radius:4px;'
        'font:12px/1.6 sans-serif;"><b>Displacement state</b>' + rows + "</div>"
    )
    folium_map.get_root().html.add_child(folium.Element(html))
    

def add_displacement_layer(folium_map, gdf):
    """create new layer on folium map with the necessary displacement metrics"""
    
    layer_data = prepare_tooltip_data(gdf)

    folium.GeoJson(
        layer_data, 
        name=LAYERS["displacement"]["label"],
        style_function=lambda feature: {
            "fillColor": DISPLACEMENT_CLASS_COLORS.get(
                feature["properties"].get(DISPLACEMENT_CLASS_COL), NO_DATA_COLOR
            ), 
            "fillOpacity": 0.75,
            "color": "#ffffff",
            "weight": 1
        },
        highlight_function=lambda feature: {"weight": 3, "color": "#333333", "fillOpacity": 0.9},
        tooltip=folium.GeoJsonTooltip(
            fields=TOOLTIP_FIELDS,
            aliases=TOOLTIP_ALIASES,
            sticky=True
        )
    ).add_to(folium_map)
    
    #add_legend(folium_map)
    