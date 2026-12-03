# -*- coding: utf-8 -*-
"""
This file is responsible for handling the "Reports" tab of the webapp. 

Created on Wed Dec  2 15:22:37 2026

@author: yuseofj
"""

import pandas as pd 
import plotly.express as px
import streamlit as st 

from config import (
    DISPLACEMENT_CLASS_COLORS,
    NO_DATA_COLOR,
    MIN_RECENT_EVENTS,
    RATIO_DOWN,
    RATIO_UP,
    REPORT_COLS,
    BASELINE_MONTHS,
    DISPLACED_LABEL,
    DISPLACEMENT_CLASS_COLORS,
    NO_DATA_COLOR,
    TS_DATE_COL,
    TS_GOV_COL,
    TS_VALUE_COL,
    TS_VALUE_LABEL,
)


ACCENT = "#d73027"
MUTED_BAR = "#4b5563"
STATE_DOTS = {
    "High+Accelerating": "🔴",
    "High+Stable": "🟠",
    "Low+Accelerating": "🟡",
    "Stable": "🟢",
}


#########
# HELPERS
#########


def is_num(v):
    return pd.notna(v) and abs(v) != float("inf")


def state_of(row):
    s = row["displacement_state"]
    return s if s in DISPLACEMENT_CLASS_COLORS else "No data"


def fmt_int(v):
    return f"{int(v):,}" if is_num(v) else "n/a"


def fmt_date(v):
    d = pd.to_datetime(v, errors="coerce") if v is not None else pd.NaT
    return d.strftime("%d %b %Y") if pd.notna(d) else "n/a"


def text_color(hex_color):
    """Black or white text, whichever reads better on the given background color."""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return "#111111" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#ffffff"


def get(row, field):
    """Get the value for the corresponding column name in the analysis pipeline csv"""
    col = REPORT_COLS.get(field)
    if col is None or col not in row.index:
        return None
    value = row[col]
    return None if pd.isna(value) else value


def valid_ratio(r):
    try:
        r = float(r)
    except (TypeError, ValueError):
        return None
    return r if pd.notna(r) and r>0 and r!=float("inf") else None


def is_low_confidence(row):
    """True if the 3-month recent window has too few events to trust the trends/ratios"""
    n = get(row, "recent_events")
    if n is None:
        return None
    return float(n) < MIN_RECENT_EVENTS


##########################
# STAKEHOLDER TRANSLATIONS
##########################


def ratio_phrase(ratio, up_text, down_text, same_text):
    """Turn a ratio into plain language, e.g 2.0 -> 'People are being displaced 2x faster'."""
    ratio = valid_ratio(ratio)
    if ratio is None:
        return "Not enough data to calculate."
    if ratio >= 1.05:
        return up_text.format(x=f"ratio:.1f")
    if ratio <= 0.95:
        return down_text.format(x=f"{1 / ratio:.1f}")
    return same_text


def suggest_response(row, state):
    """Data-indicative, rule-based suggestions. Returns (headline, [reasons])."""
    rate = valid_ratio(get(row, "rate_ratio"))
    freq = valid_ratio(get(row, "freq_ratio"))
    sev = valid_ratio(get(row, "severity_ratio"))
    surge = bool(get(row, "surge_flag"))
    reasons = [f"Displacement state: {state}"]
    
    if freq is not None:
        reasons.append(f"Event frequency {freq:.2f}x baseline (rising if >= {RATIO_UP})")
    if sev is not None:
        reasons.append(f"Severity per even {sev:.2f}x baseline (rising if >= {RATIO_UP})")
    
    if state == "No data":
        return "Insufficient data to suggest a response.", reasons
    
    if is_low_confidence(row):
        n = int(get(row, "recent_events"))
        reasons.append(f"Only {n} events in the recent window (minimum {MIN_RECENT_EVENTS} needed for a reliable ratio)")
        return "Keep monitoring: too few recent events to judge the change reliably.", reasons
    
    if freq is None or sev is None:
        reasons.append("Frequency/severity ratios unavailable; using displacement state only")
        if "Accelerating" in state:
            return "Deteriorating: prioritize a rapid needs assessment.", reasons
        return "No sign of acceleration: continue routine monitoring.", reasons
    
    freq_up = freq >= RATIO_UP 
    sev_up = sev >= RATIO_UP
    
    if surge:
        reasons.append("The recent change is concentrated in a single surge. Check whether is it sustained before scaling up.")
        
    if freq_up and sev_up:
        headline = "Escalating on both fronts (more events, more people displaced per event): prioritize rapid needs assessment."
    elif freq_up:
        headline = "Incidents are becoming more frequent: strengthen monitoring and community-level protective presence."
    elif sev_up:
        headline = "Incidents are becoming larger: prepare surge capacity (shelter, relief items) for large single events."
    elif rate is not None and rate <= RATIO_DOWN:
        headline = "Displacement is easing: continue monitoring."
    elif state.startswith("High"):
        headline = "Sustained high displacement without acceleration: maintain current response and review needs."
    else: 
        headline = "No sign of deterioration: routine monitoring."
    return headline, reasons


########################
# LEFT: GOVERNORATE LIST
########################


def render_gov_list(gdf, names, selected):
    st.subheader("Governorates")
    states = gdf.set_index("adm2_name")["displacement_state"]
    
    # puts buttons in a fixed height box (scrolls if the list is long)
    with st.container(height=560, border=False): 
        for name in names:
            
            # get displacement state color associated with this gov
            dot = STATE_DOTS.get(states.get(name),  "⚪")
            
            # create a button for each gov
            if st.button(
                f"{dot} {name}",
                key=f"gov_btn_{name}",
                type="primary" if name == selected else "secondary",
                use_container_width=True,
            ):
                # if button is clicked, store the slected gov name and rerun container
                # so selected name is highlighted and report container pertains to this gov
                st.session_state["selected_gov"] = name 
                st.rerun()
                
                
######################
# RIGHT: POLICY REPORT 
######################


def render_header(name, row):
    """Currently displays gov name, displacement class color, and deterioration rate"""
    displacement_class = row["displacement_class"]    
    color = DISPLACEMENT_CLASS_COLORS.get(displacement_class, NO_DATA_COLOR)
    trend = row['deterioration_ratio'] if pd.notna(row['deterioration_ratio']) else "n/a"
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:0.9rem;flex-wrap:wrap;'>"
        f"<span style=\"font-family:'Fraunces',Georgia,serif;font-size:2rem;font-weight:700;\">{name}</span>"
        f"<span style='background:{color};color:{text_color(color)};padding:0.2rem 0.7rem;"
        f"border-radius:999px;font-size:0.8rem;font-weight:600;'>{displacement_class}</span>"
        f"<span style='color:#9ca3af;font-size:0.9rem;'>Trend: {trend}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )
    

def render_topline(gdf, row):
    st.markdown("#### Topline Summary")
    values = gdf[REPORT_COLS.get("total_displaced")]
    mine = row[REPORT_COLS.get("total_displaced")]
    rank = int(values.rank(ascending=False, method="min")[row.name]) if is_num(mine) else None
    total = values.sum()
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    