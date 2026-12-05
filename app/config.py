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
    'displacement_state'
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

#############
# REPORTS TAB
#############

# analysis pipeline is still in development, so column names are mapped here 
# to make future refactors simpler, and avoid pipeline code in app code
REPORT_COLS = {
    "total_displaced":  "num_displaced_total",
    "total_events":     "num_events_total",
    "last_event_date":  "last_displacement",
    "rate_ratio":       "deterioration_ratio", # recent monthly rate / baseline monthly rate (displaced)
    "freq_ratio":       "event_frequency_ratio",   # recent events per month / baseline events per month
    "severity_ratio":   "severity_ratio",    # recent displaced per event / baseline displaced per event
    "recent_displaced": "num_displaced_last_3_months",
    "prior_displaced":  "num_displaced_previous_9_months",
    "recent_events":    "num_events_last_3_months",
    "prior_events":     "num_events_previous_9_months",
    "surge_flag":       "surge_flag",  # True if the recent change is driven by one surge
    "region":           "adm1_name",
    "governorate_name": "adm2_name",
    "displacement_state":"displacement_state",
}

RECENT_MONTHS = 3      # "recent" window
BASELINE_MONTHS = 9    # comparison window before it
RATIO_UP = 1.25        # ratio >= this counts as "rising"
RATIO_DOWN = 0.8       # ratio <= this counts as "easing"
MIN_RECENT_EVENTS = 5  # fewer recent events than this = low confidence

TIMESERIES_PATH = PROCESSED_DIR / "displacement" / "cumulative_displacement.csv"
TS_GOV_COL = "adm2_name"
TS_DATE_COL = "YEAR_WEEK"
TS_VALUE_COL = "num_displaced_cumulative"
TS_VALUE_LABEL = "People displaced (cumulative)"