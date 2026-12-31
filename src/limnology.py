"""
Coupled Polymictic Vollenweider Mass Balance ODE Models & Wave Shear Physics
"""

import numpy as np

def compute_bottom_wave_shear(wind_speed_ms=8.0, depth_m=8.9, fetch_m=30000.0, rho=1000.0, f_w=0.015):
    """
    Computes shallow-lake wave-orbital bottom shear stress tau_b (N/m^2).
    """
    g = 9.81
    # Shallow water wave forecasting (CERC / JONSWAP)
    dim_depth = g * depth_m / (wind_speed_ms ** 2)
    dim_fetch = g * fetch_m / (wind_speed_ms ** 2)
    
    # Significant wave height H_s
    h_s = (wind_speed_ms ** 2 / g) * 0.283 * np.tanh(0.53 * (dim_depth ** 0.75)) * np.tanh(
        (0.0125 * (dim_fetch ** 0.42)) / np.tanh(0.53 * (dim_depth ** 0.75))
    )
    
    # Peak wave period T_p
    t_p = (wind_speed_ms / g) * 7.54 * np.tanh(0.833 * (dim_depth ** 0.375)) * np.tanh(
        (0.077 * (dim_fetch ** 0.25)) / np.tanh(0.833 * (dim_depth ** 0.375))
    )
    
    omega = 2.0 * np.pi / t_p
    # Dispersion relation approximation for peak wavenumber k
    k = omega / np.sqrt(g * depth_m)
    
    # Bottom orbital velocity amplitude u_b
    u_b = (np.pi * h_s) / (t_p * np.sinh(k * depth_m))
    
    # Bottom wave shear stress tau_b = 0.5 * rho * f_w * u_b^2
    tau_b = 0.5 * rho * f_w * (u_b ** 2)
    return float(tau_b), float(u_b), float(h_s), float(t_p)

def coupled_polymictic_ode_system(t, y, params):
    """
    Coupled differential equations governing pelagic water column and mobile sediment P mass balances.
    
    Variables:
    ----------
    y[0] : M_w (water column P mass, tonnes)
    y[1] : M_s (mobile sediment P mass, tonnes)
    """
    m_w, m_s = y[0], y[1]
    
    v_l = params["V_L"]
    a_l = params["A_L"]
    q_out = params["Q_out"]
    v_s = params["v_s"]
    k_burial = params["k_burial"]
    k_rel = params.get("k_rel", 0.032)
    l_ext = params["L_ext_func"](t)
    
    c_w = m_w / v_l # tonnes / m^3
    
    # Internal recycling flux
    f_int = k_rel * m_s
    
    dm_w_dt = l_ext + f_int - (q_out * c_w) - (v_s * a_l * c_w)
    dm_s_dt = (v_s * a_l * c_w) - f_int - (k_burial * m_s)
    
    return [dm_w_dt, dm_s_dt]
