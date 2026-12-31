"""
Econometric Structural Breakpoint and Time-Series Diagnostic Procedures
"""

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy import stats

def compute_chow_test_statistic(y, X, split_idx):
    """
    Computes classical Chow Breakpoint Test F-statistic.
    """
    n = len(y)
    k = X.shape[1]
    
    # Pooled regression
    res_pooled = sm.OLS(y, X).fit()
    rss_pooled = np.sum(res_pooled.resid ** 2)
    
    # Pre-break regression
    res_pre = sm.OLS(y[:split_idx], X[:split_idx]).fit()
    rss_pre = np.sum(res_pre.resid ** 2)
    
    # Post-break regression
    res_post = sm.OLS(y[split_idx:], X[split_idx:]).fit()
    rss_post = np.sum(res_post.resid ** 2)
    
    df1 = k
    df2 = n - 2 * k
    
    num = (rss_pooled - (rss_pre + rss_post)) / df1
    denom = (rss_pre + rss_post) / df2
    f_stat = num / denom
    p_val = 1.0 - stats.f.cdf(f_stat, df1, df2)
    
    return float(f_stat), float(p_val)

def qlr_sup_wald_test(y, X, trim=(0.15, 0.85)):
    """
    Executes Quandt Likelihood Ratio (QLR) sup-Wald test for unknown breakpoint.
    """
    n = len(y)
    start_idx = int(n * trim[0])
    end_idx = int(n * trim[1])
    
    f_stats = []
    indices = []
    
    for idx in range(start_idx, end_idx):
        f, p = compute_chow_test_statistic(y, X, idx)
        f_stats.append(f)
        indices.append(idx)
        
    sup_f = max(f_stats)
    peak_idx = indices[np.argmax(f_stats)]
    return float(sup_f), int(peak_idx), f_stats
