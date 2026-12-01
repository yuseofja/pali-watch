# -*- coding: utf-8 -*-
"""
Cached data loading for the streamlit map

The analysis pipeline (currently notebooks/) is responsible for calculating all
of the metrics and exporting to geojson. This file simply reads the layer file.

Created on Sun Nov 29 15:10:08 2026

@author: yuseofj
"""

import logging
import streamlit as st
import geopandas as gpd
from pathlib import Path

from config import MAP_CRS, DISPLACEMENT_LAYER_PATH, DISPLACEMENT_REQUIRED_COLUMNS

logger = logging.getLogger(__name__) 


@st.cache_data(show_spinner=True)
def read_geo_layer(path_str, mtime, required_columns):
    '''
    Read and check a GeoJSON layer

    Parameters
    ----------
    path_str : str
    mtime : float
    required_columns : list

    Returns
    -------
    gdf: GeoDataFrame

    '''
    
    # load geojson as geodataframe
    path = Path(path_str)
    gdf = gpd.read_file(path)
    
    # ensure all required columns are present
    missing = [col for col in required_columns if col not in gdf.columns.tolist()]
    if missing != []:
        raise ValueError(
            f"{path.name} is missing required columns: {missing}"    
        )
        
    # ensure correct crs 
    if gdf.crs is None:
        gdf = gdf.set_crs(MAP_CRS)
    elif gdf.crs.to_epsg() != MAP_CRS.split(':')[1]: # i.e. 4326 in the case of "EPSG:4326"
        gdf = gdf.to_crs(MAP_CRS)
    
    # log any missing values in case these came from upstream in analysis pipeline
    nulls = gdf[list(required_columns)].isna().sum()
    nulls = nulls[nulls > 0]
    if not nulls.empty:
        logger.warning("%s has nulls in required columns: %s", path.name, nulls.to_dict())
    
    return gdf


def load_geo_layer(path, required_columns):
    if not path.exists():
        raise ValueError(
            f"{path} not found. Ensure analysis pipeline was run so the file was exported to this location"    
        )
    return read_geo_layer(str(path), path.stat().st_mtime, list(required_columns))


def load_displacement_layer():
    """Governorate polygons with displacement metrics"""
    return load_geo_layer(DISPLACEMENT_LAYER_PATH, DISPLACEMENT_REQUIRED_COLUMNS)


# sprint 2: add one function per new data file, in the same three-line shape, e.g.
# def load_coverage_layer():
#     return _load_geo_layer(COVERAGE_LAYER_PATH, COVERAGE_REQUIRED_COLUMNS)    