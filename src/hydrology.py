"""
Hydrometric Scaling, FWMC, and Catchment Memory Formulations
"""

import numpy as np
import pandas as pd

def scale_discharge(gauge_flow, a_gauged, a_total, gamma=1.0):
    """
    Scales gauged discharge to tributary mouth using generalized drainage area ratio.
    """
    scale_factor = (float(a_total) / float(a_gauged)) ** float(gamma)
    return np.asarray(gauge_flow, dtype=float) * scale_factor

def flow_weighted_mean_concentration(concentrations, discharges):
    """
    Calculates Flow-Weighted Mean Concentration (FWMC, mg/L).
    """
    c = np.asarray(concentrations, dtype=float)
    q = np.asarray(discharges, dtype=float)
    
    total_q = np.sum(q)
    if total_q == 0:
        return 0.0
    return float(np.sum(c * q) / total_q)

def antecedent_precipitation_index(daily_precip, decay=0.985, window=90):
    """
    Calculates Antecedent Precipitation Index (API) capturing deep catchment saturation.
    
    Parameters:
    -----------
    daily_precip : array-like or pd.Series
        Daily precipitation sequence (mm)
    decay : float
        Recession coefficient lambda (default 0.985)
    window : int
        Window length (days)
        
    Returns:
    --------
    np.ndarray
        API time-series
    """
    p = np.asarray(daily_precip, dtype=float)
    api = np.zeros_like(p)
    running_val = 0.0
    for i in range(len(p)):
        running_val = running_val * decay + p[i]
        api[i] = running_val
    return api
