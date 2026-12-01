# -*- coding: utf-8 -*-
"""
Streamlit map config values

Created on Sun Nov 29 15:37:50 2026

@author: yuseofj
"""

from pathlib import Path

########
# PATHS
########

# navigated from this file (config.py), so they work wherever Streamlit is launched from.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DISPLACEMENT_LAYER_PATH = PROCESSED_DIR / "displacement" / "displacement_summary.geojson"

######################
# LAYER CONFIGURATIONS
######################

LAYERS = {
    'displacement': {
            'label': "Displacement Trends",
            'default_on': True,
            'sprint': 1,
    },
    'coverage': {
        'label': 'Aid Coverage',
        'default_on': False,
        'sprint': 2,
    },
    # this one is a maybe since conflict analysis is limited to aggregation at the admin1 level (i.e. West Bank, Gaza)
    'conflict': {
        'label': 'Conflict Events (ACLED)',
        'default_on': False,
        'sprint': 2,
    },
    'infrastructure': {
        'label': 'Checkpoints & Settlements',
        'default_on': False,
        'sprint': 2,
    },
}

######################
# DISPLACEMENT PALETTE
######################

# 4-state displacement color palette.
# keys must match the values in the `displacement_state` column displacement summary
# TODO: rename this accordingly
DISPLACEMENT_CLASS_COLORS = {
    'High+Accelerating': '#d73027',
    'High+Stable':       '#fc8d59',
    'Low+Accelerating':  '#fee08b',
    'Stable':            '#91cf60',
}
# used for any governorate whose state is missing or not in the palette above.
NO_DATA_COLOR = '#bdbdbd'

##################
# REQUIRED COLUMNS
##################

# columns needed by the displacement layer (map and any charts)
DISPLACEMENT_REQUIRED_COLUMNS = [
    "adm2_name",
    "displaced_per_month_last_1_month",
] 

##############
# MAP DEFAULTS
##############

MAP_CENTER = [31.9, 35.2] # West Bank, near Jerusalem
MAP_ZOOM = 8
MAP_CRS = "EPSG:4326"

MAP_TILES = 'OpenStreetMap'

##############
# APP SETTINGS 
##############

CURRENT_SPRINT = 1 # layers with sprint > CURRENT_SPRINT will be greyed out in sidebar

