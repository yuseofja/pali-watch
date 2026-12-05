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
    TS_DATE_COL,
    TS_GOV_COL,
    TS_VALUE_COL,
    TS_VALUE_LABEL,
    RECENT_MONTHS,
    BASELINE_MONTHS,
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
    s = row[REPORT_COLS.get("displacement_state")]
    return s if s in DISPLACEMENT_CLASS_COLORS else "No data"


def fmt_int(v):
    return f"{int(v):,}" if is_num(v) else "n/a"


def fmt_date(v, dashes=False):
    d = pd.to_datetime(v, errors="coerce") if v is not None else pd.NaT
    if dashes:
       return d.strftime("%d-%m-%y") if pd.notna(d) else "n/a"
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


def days_between(earlier, later):
    """Whole days from `earlier` to `later`, or None if either date is missing."""
    a = pd.to_datetime(earlier, errors="coerce") if earlier is not None else pd.NaT
    b = pd.to_datetime(later, errors="coerce") if later is not None else pd.NaT
    if pd.isna(a) or pd.isna(b):
        return None
    return (b - a).days


##########################
# STAKEHOLDER TRANSLATIONS
##########################


def ratio_phrase(ratio, up_text, down_text, same_text):
    """Turn a ratio into plain language, e.g 2.0 -> 'People are being displaced 2x faster'."""
    ratio = valid_ratio(ratio)
    if ratio is None:
        return "Not enough data to calculate."
    if ratio >= 1.05:
        return up_text.format(x=f"{ratio:.1f}")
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
        reasons.append(f"Severity per event {sev:.2f}x baseline (rising if >= {RATIO_UP})")
    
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
    states = gdf.set_index(REPORT_COLS.get("governorate_name"))[REPORT_COLS.get("displacement_state")]
    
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


def render_header(name, row, min_date_in_data, max_date_in_data):
    """Currently displays gov name, displacement class color, and deterioration rate"""
    displacement_class = row[REPORT_COLS.get("displacement_state")]    
    color = DISPLACEMENT_CLASS_COLORS.get(displacement_class, NO_DATA_COLOR)
    deter_rate_col = REPORT_COLS.get("rate_ratio")
    trend = f"{row[deter_rate_col]:.2f}x" if pd.notna(row[deter_rate_col]) else "n/a"
    st.markdown(
        f"<div style='display:flex;align-items:center;gap:0.9rem;flex-wrap:wrap;'>"
        f"<span style=\"font-family:'Fraunces',Georgia,serif;font-size:2rem;font-weight:700;\">{name}</span>"
        f"<span style='background:{color};color:{text_color(color)};padding:0.2rem 0.7rem;"
        f"border-radius:999px;font-size:0.8rem;font-weight:600;'>{displacement_class}</span>"
        f"<span style='color:#9ca3af;font-size:0.9rem;'>Trend: {trend}</span>"
        f"</div>",
        unsafe_allow_html=True,
    )
    '''
    bits = [f"Recent = last {RECENT_MONTHS} months, compared with the prior {BASELINE_MONTHS} months"]
    if max_date_in_data:
        bits.insert(0, f"Reported displacement between {fmt_date(min_date_in_data)} and {fmt_date(max_date_in_data)}")
    st.caption(" · ".join(bits)) 
    '''
    st.caption(f"Reported displacement between {fmt_date(min_date_in_data)} and {fmt_date(max_date_in_data)}") 

     

def render_topline(gdf, row, dataset_start_date, dataset_end_date, filter_for_west_bank=True):
    st.markdown("#### Topline Summary")
    
    if filter_for_west_bank:
        wb_filter = gdf[REPORT_COLS.get("region")].str.contains("West", na=False)
        wb_str = " West Bank "
        gdf_num_displaced = gdf[wb_filter][REPORT_COLS.get("total_displaced")]
    else:
        wb_str = " "
        gdf_num_displaced = gdf[REPORT_COLS.get("total_displaced")]
    
    total_displaced_this_gov = row[REPORT_COLS.get("total_displaced")]
    rank = int(gdf_num_displaced.rank(ascending=False, method="min")[row.name]) if is_num(total_displaced_this_gov) else None
    total_displaced = gdf_num_displaced.sum()
    last_event = get(row, 'last_event_date')
    days_since_last_event = days_between(last_event, dataset_end_date)
    
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Displaced", fmt_int(get(row, 'total_displaced')), help=f"Recorded displacement between {dataset_start_date} and {dataset_end_date}")
    c2.metric("Total Events", fmt_int(get(row, 'total_events')), help=f"Displacement events recorded between {dataset_start_date} and {dataset_end_date}")
    c3.metric(
           "Since Last Event",
           "n/a" if days_since_last_event is None else f"{days_since_last_event} day" + ("" if days_since_last_event == 1 else "s"),
           help=f"Days between this governorate's last reported event ({fmt_date(last_event)}) "
                f"and the end of the data ({fmt_date(dataset_end_date)})",
    )    
    c4.metric("Rank", f"#{rank} of {len(gdf_num_displaced)}" if rank else "n/a", help=f"Ranked by total reported displacement since {dataset_start_date}")
    if rank and total_displaced:
        st.caption(f"{total_displaced_this_gov / total_displaced:.1%} of Total Displaced across all{wb_str}governorates ({fmt_int(total_displaced_this_gov)} people).")
    
    
def rate_line(recent, prior, unit):
    """ 'x in last 3 months vs y in prior 9 mo (a/mo vs b/mo)' when both counts available """
    if recent is None or prior is None:
        return ""
    else: 
        return (
            f"{recent:,.0f} {unit} in the last {RECENT_MONTHS} months vs {prior:,.0f} in the prior {BASELINE_MONTHS} "
            f"({recent / RECENT_MONTHS:,.1f}/mo vs {prior / BASELINE_MONTHS:,.1f}/mo)"
        )
    

def render_change_card(col, title, ratio, up, down, same, detail):
    ratio = valid_ratio(ratio)
    with col:
        with st.container(border=True):
            st.caption(title)
            st.markdown(f"### {f'{ratio:.2f}×' if ratio else 'n/a'}")
            st.write(ratio_phrase(ratio, up, down, same))
            if detail:
                st.caption(detail)
                

def render_changes(row):
    st.markdown('#### Recent Changes')
    st.caption(f"Recent = last {RECENT_MONTHS} months, compared with the prior {BASELINE_MONTHS} months")
    displaced_recent, displaced_prior = get(row, 'recent_displaced'), get(row, 'prior_displaced')
    events_recent, events_prior = get(row, 'recent_events'), get(row, 'prior_events')
    
    c1, c2, c3 = st.columns(3)
    render_change_card(
        c1, "Detererioration Ratio", get(row, "rate_ratio"),
        "People are being displaced {x}x faster in recent months.",
        "People are being displaced {x}x slower in recent months.",
        "People are being displaced at about the same rate as before.",
        rate_line(displaced_recent, displaced_prior, "displaced")
    )
    render_change_card(
        c2, "Event Frequency Ratio", get(row, "freq_ratio"),
        "{x}× more displacement events per month than before.",
        "{x}× fewer displacement events per month than before.",
        "About the same number of displacement events per month.",
        rate_line(events_recent, events_prior, "events")
    )
    severity_detail = ""
    if None not in (displaced_recent, displaced_prior, events_recent, events_prior) and events_recent and events_prior:
        severity_detail = f"{displaced_recent / events_recent:,.0f} displaced per event recently vs {displaced_prior / events_prior:,.0f} before"
    render_change_card(
        c3, "Severity Ratio", get(row, "severity_ratio"),
       "{x}× more people displaced per event than before.",
       "{x}× fewer people displaced per event than before.",
       "About the same number of people displaced per event.",
       severity_detail,
    )
    
    # confidence and surge flags, so a dramatic ratio built on a handful of events isn't over-read
    if is_low_confidence(row):
        st.warning(
            f"Low confidence: only {int(events_recent)} displacement events in the last {RECENT_MONTHS} months"
            f"Treat ratios as indiciative."
        )
    
    if get(row, "surge_flag"):
        st.info("Surge: the recent change is drivien by single large displacement event rather than sustained trend.")
    
    
def render_response(row):
    st.markdown("#### Suggested Response (indicated by data)")
    headline, reasons = suggest_response(row, state_of(row))
    with st.container(border=True):
        st.markdown(f"**{headline}**")
        st.caption("Why:  \n" + "  \n".join(reasons))
    st.caption(
        "Rule-based suggestion from displacement data only. This does not take into account needs on the ground,"
        "access constraints, or what other organizations are already doing (🚧 UNDER CONSTRUCTION 🚧)"
    )
    

def comparison_chart(gdf, selected):
    """All governorates ranked, with selected one highlighted"""
    gov_name_column = REPORT_COLS.get('governorate_name')
    num_displaced_col = REPORT_COLS.get('total_displaced')
    displaced_label = "Total Displaced"
    if "year" in num_displaced_col:
        displaced_label = displaced_label + " (12 months before data end date)"
    df = pd.DataFrame(gdf.drop(columns="geometry", errors="ignore"))[[gov_name_column, num_displaced_col]]
    df["color"] = [ACCENT if g == selected else MUTED_BAR for g in df[gov_name_column]]
    fig = px.bar(
        df, x=num_displaced_col, y=gov_name_column, orientation='h',
        labels={num_displaced_col: displaced_label, gov_name_column: ""},
    )
    fig.update_traces(marker_color=df["color"])
    fig.update_yaxes(categoryorder="total ascending")
    fig.update_layout(
        height=max(300, 26 * len(df) + 80), margin=dict(l=0, r=10, t=10, b=0), showlegend=False,
    )
    return fig


def timeseries_chart(timeseries, selected):
    df = timeseries[timeseries[TS_GOV_COL] == selected].sort_values(TS_DATE_COL)
    if df.empty:
        return None
    fig = px.area(df, x=TS_DATE_COL, y=TS_VALUE_COL, labels={TS_DATE_COL: "", TS_VALUE_COL: TS_VALUE_LABEL})
    fig.update_traces(
        line_color=ACCENT,
        fillcolor="rgba(215,48,39,0.25)",
        mode="lines+markers",
        marker=dict(size=7, color=ACCENT),
    )
    fig.update_layout(height=300, margin=dict(l=0, r=10, t=10, b=0))
    return fig


def render_context(gdf, timeseries, selected):
    st.markdown("#### Context")
    st.markdown("**Cumulative Displacement Over Time**")
    fig = timeseries_chart(timeseries, selected) if timeseries is not None else None
    if fig is not None:
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.caption("No time series for this governorate yet. Export it to data/processed to show trend chart here")
    st.markdown("**How it compares**")
    st.plotly_chart(comparison_chart(gdf, selected), use_container_width=True)
                                                             
    
def render_notes():
    with st.expander("Methodology and limitations"):
        st.markdown(
            "- **Windows:** the deterioration, frequency and severity ratios compare the recent monthly rate "
            "with the monthly rate over the baseline window. Deterioration ≈ frequency × severity.\n"
            "- **Confidence:** ratios built on very few events are volatile and are flagged.\n"
            "- **Not captured:** cause of displacement, who is displaced, and where inside the governorate.\n"
            "- **Source and reporting lag:** TODO (dataset name, publisher, how often it updates, known undercounting)."
        )
        

def render_details(gdf, timeseries, selected):
    row = gdf[gdf[REPORT_COLS.get('governorate_name')] == selected].iloc[0]
    max_date_in_data = fmt_date(timeseries[TS_DATE_COL].max()) if timeseries is not None else None
    min_date_in_data = fmt_date(timeseries[TS_DATE_COL].min()) if timeseries is not None else None
    render_header(selected, row, min_date_in_data, max_date_in_data) 
    st.write("")
    render_topline(gdf, row, min_date_in_data, max_date_in_data)
    st.write("")
    render_changes(row)
    st.write("")
    render_response(row)
    st.write("")
    render_context(gdf, timeseries, selected)
    render_notes()


def render_reports_tab(gdf, timeseries=None):
    """gdf: displacement layer. ts: optional long-format time series DataFrame (or None)."""
    gov_name_column = REPORT_COLS.get('governorate_name')
    names = sorted(gdf[gov_name_column].dropna().unique())

    # nothing selected yet: default to most displaced governorate so the panel is never empty
    selected = st.session_state.get("selected_gov")
    if selected not in names:
        selected = gdf.sort_values(REPORT_COLS.get('total_displaced'), ascending=False)[gov_name_column].iloc[0]
        st.session_state["selected_gov"] = selected
        
    list_col, detail_col = st.columns([1,3], gap="large")
    with list_col:
        render_gov_list(gdf, names, selected)
    with detail_col:
        with st.container(border=True):
            render_details(gdf, timeseries, selected)
    
    
 