"""
Dual Nutrient Load Estimators and Bias-Correction Algorithms
"""

import numpy as np

def beale_ratio_estimator(sample_loads, sample_flows, mean_daily_flow, n_samples=None):
    """
    Computes Beale's Stratified Ratio Estimator with Tin's small-sample bias correction.
    
    Parameters:
    -----------
    sample_loads : array-like
        Observed discrete sample loads (kg/d)
    sample_flows : array-like
        Observed discrete sample discharges (m^3/s)
    mean_daily_flow : float
        Population mean daily discharge for the period (m^3/s)
    n_samples : int, optional
        Sample size (defaults to len(sample_loads))
        
    Returns:
    --------
    float
        Annual nutrient mass load (tonnes/yr)
    """
    s_l = np.asarray(sample_loads, dtype=float)
    s_q = np.asarray(sample_flows, dtype=float)
    n = len(s_l) if n_samples is None else n_samples
    
    if n < 3:
        return float(np.mean(s_l) * 365.25 / 1000.0)
        
    y_bar = float(np.mean(s_l))
    x_bar = float(np.mean(s_q))
    mu_x = float(mean_daily_flow)
    
    s_yy = float(np.var(s_l, ddof=1))
    s_xx = float(np.var(s_q, ddof=1))
    s_xy = float(np.cov(s_l, s_q)[0, 1])
    
    # Beale correction factor theta
    denom = 1.0 + (1.0 / n) * (s_xx / (x_bar**2))
    if denom == 0:
        theta = 1.0
    else:
        theta = (1.0 + (1.0 / n) * (s_xy / (y_bar * x_bar))) / denom
        
    mean_daily_load = mu_x * (y_bar / x_bar) * theta
    return float((mean_daily_load * 365.25) / 1000.0)

def duan_smearing_factor(residuals):
    """
    Computes Duan's Non-Parametric Smearing Factor for log-linear regressions.
    
    Parameters:
    -----------
    residuals : array-like
        Regression residuals in log-space (ln(C) - ln(C_hat))
        
    Returns:
    --------
    float
        Smearing bias correction factor (BCF)
    """
    res = np.asarray(residuals, dtype=float)
    return float(np.mean(np.exp(res)))

def fit_piecewise_rating_curve(flows, concentrations, q_split=None):
    """
    Fits segmented piecewise log-linear rating curves separated by median or percentile discharge.
    
    Returns:
    --------
    dict
        Fitted parameters (alpha_base, beta_base, alpha_spate, beta_spate, smearing factors)
    """
    q = np.asarray(flows, dtype=float)
    c = np.asarray(concentrations, dtype=float)
    
    mask = (q > 0) & (c > 0)
    q_valid, c_valid = q[mask], c[mask]
    
    if q_split is None:
        q_split = float(np.median(q_valid))
        
    base_mask = q_valid < q_split
    spate_mask = q_valid >= q_split
    
    # Baseflow regression
    p_base = np.polyfit(np.log(q_valid[base_mask]), np.log(c_valid[base_mask]), 1)
    res_base = np.log(c_valid[base_mask]) - (p_base[1] + p_base[0] * np.log(q_valid[base_mask]))
    bcf_base = duan_smearing_factor(res_base)
    
    # Spate regression
    p_spate = np.polyfit(np.log(q_valid[spate_mask]), np.log(c_valid[spate_mask]), 1)
    res_spate = np.log(c_valid[spate_mask]) - (p_spate[1] + p_spate[0] * np.log(q_valid[spate_mask]))
    bcf_spate = duan_smearing_factor(res_spate)
    
    return {
        "q_split": q_split,
        "beta_base": p_base[0],
        "alpha_base": p_base[1],
        "bcf_base": bcf_base,
        "beta_spate": p_spate[0],
        "alpha_spate": p_spate[1],
        "bcf_spate": bcf_spate,
    }
