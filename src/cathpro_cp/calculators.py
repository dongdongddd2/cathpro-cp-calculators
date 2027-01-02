"""Core cathodic protection engineering formulas (DNV-RP-B401, NACE SP0169, Dwight 1936)."""

import math
from typing import Dict, Union

HOURS_PER_YEAR = 8760.0

ALLOY_LIBRARY: Dict[str, Dict[str, Union[float, str]]] = {
    "HYAL_SEAWATER_DNV": {
        "standard": "DNV-RP-B401 (DNV TAS0000505 certifies HYAL Al-Zn-In alloy material only)",
        "capacity_ah_per_kg": 2000.0,
        "closed_circuit_potential_v_ag_agcl": -1.05,
        "density_kg_per_m3": 2750.0,
    },
    "HYAL_MUD_DNV": {
        "standard": "DNV-RP-B401 Seabed Mud <=30 C (DNV TAS0000505 alloy material approved)",
        "capacity_ah_per_kg": 1500.0,
        "closed_circuit_potential_v_ag_agcl": -1.05,
        "density_kg_per_m3": 2750.0,
    },
    "ZINC_ASTM_B418_TYPE_I": {
        "standard": "ASTM B418 Type I / MIL-DTL-18001L Marine Seawater",
        "capacity_ah_per_kg": 780.0,
        "closed_circuit_potential_v_ag_agcl": -1.03,
        "density_kg_per_m3": 7130.0,
    },
    "ZINC_ASTM_B418_TYPE_II": {
        "standard": "ASTM B418 Type II Soil & AC Mitigation (Fe <= 0.0014%)",
        "capacity_ah_per_kg": 740.0,
        "closed_circuit_potential_v_cse": -1.10,
        "density_kg_per_m3": 7140.0,
    },
    "MAGNESIUM_ASTM_B843_M1C": {
        "standard": "ASTM B843 M1C High-Potential Magnesium (50% efficiency per ASTM G97)",
        "capacity_ah_per_kg": 1100.0,
        "open_circuit_potential_v_cse": -1.72,
        "density_kg_per_m3": 1740.0,
    },
    "MAGNESIUM_ASTM_B843_AZ63B": {
        "standard": "ASTM B843 AZ63B / H1C Standard Magnesium (50% efficiency)",
        "capacity_ah_per_kg": 1100.0,
        "open_circuit_potential_v_cse": -1.52,
        "density_kg_per_m3": 1770.0,
    },
}

ZINC_RIBBON_PROFILES: Dict[str, Dict[str, Union[float, str]]] = {
    "ZR-SUP-II": {"name": "Super", "width_mm": 31.75, "height_mm": 25.40, "unit_mass_kg_per_m": 3.570, "core_dia_mm": 4.70},
    "ZR-PLS-II": {"name": "Plus", "width_mm": 22.23, "height_mm": 15.88, "unit_mass_kg_per_m": 1.785, "core_dia_mm": 3.43},
    "ZR-STD-II": {"name": "Standard", "width_mm": 14.28, "height_mm": 12.70, "unit_mass_kg_per_m": 0.893, "core_dia_mm": 3.30},
    "ZR-JNR-II": {"name": "Small", "width_mm": 10.32, "height_mm": 8.73, "unit_mass_kg_per_m": 0.372, "core_dia_mm": 2.92},
}


# Retain historical profile keys for callers using the original lookup table.
ZINC_RIBBON_PROFILES["ZR-01"] = ZINC_RIBBON_PROFILES["ZR-SUP-II"]
ZINC_RIBBON_PROFILES["ZR-02"] = ZINC_RIBBON_PROFILES["ZR-PLS-II"]
ZINC_RIBBON_PROFILES["ZR-03"] = ZINC_RIBBON_PROFILES["ZR-STD-II"]
ZINC_RIBBON_PROFILES["ZR-04"] = ZINC_RIBBON_PROFILES["ZR-JNR-II"]


def required_anode_mass_kg(
    mean_current_a: float,
    design_life_years: float,
    capacity_ah_per_kg: float,
    utilization_factor: float = 0.85,
) -> float:
    """Calculates required net sacrificial anode mass (kg) per DNV-RP-B401 / NACE SP0169.

    M = (I_mean * t_years * 8760) / (u * epsilon)
    """
    if mean_current_a <= 0 or design_life_years <= 0:
        raise ValueError("mean_current_a and design_life_years must be positive.")
    if capacity_ah_per_kg <= 0 or not (0.0 < utilization_factor <= 1.0):
        raise ValueError("capacity_ah_per_kg must be > 0 and utilization_factor in (0, 1].")
    return (mean_current_a * design_life_years * 8760.0) / (utilization_factor * capacity_ah_per_kg)


def dwight_vertical_anode_resistance_ohm(
    soil_resistivity_ohm_cm: float,
    length_m: float,
    diameter_m: float,
) -> float:
    """Single vertical cylindrical anode resistance to remote earth (H.B. Dwight, 1936).

    R_v = (rho / (2 * pi * L)) * (ln(8 * L / d) - 1)
    where rho is converted from ohm-cm to ohm-m (rho_m = rho_cm / 100).
    """
    if soil_resistivity_ohm_cm <= 0 or length_m <= 0 or diameter_m <= 0:
        raise ValueError("All inputs must be positive.")
    if 8.0 * length_m <= math.e * diameter_m:
        raise ValueError("Anode length_m must satisfy 8*L > e*d for vertical Dwight equation.")
    rho_m = soil_resistivity_ohm_cm / 100.0
    return (rho_m / (2.0 * math.pi * length_m)) * (math.log((8.0 * length_m) / diameter_m) - 1.0)


def dwight_horizontal_ribbon_resistance_ohm(
    soil_resistivity_ohm_cm: float,
    length_m: float,
    equiv_diameter_m: float,
    burial_depth_m: float,
) -> float:
    """Horizontal ribbon/strip anode resistance to remote earth (Dwight 1936 buried horizontal wire).

    R_h = (rho / (2 * pi * L)) * (ln(4 * L / d) + ln(2 * L / s) - 2 + s / L - s^2 / (4 * L^2))
    where L is total buried length (m), d is equivalent diameter (m), and s = 2 * burial_depth_m.
    Matches the exact Neumann image-wire integral to <0.01% for L >= 5 * s.
    """
    if soil_resistivity_ohm_cm <= 0 or length_m <= 0 or equiv_diameter_m <= 0 or burial_depth_m <= 0:
        raise ValueError("All inputs must be positive.")
    rho_m = soil_resistivity_ohm_cm / 100.0
    s = 2.0 * burial_depth_m
    term = (
        math.log((4.0 * length_m) / equiv_diameter_m)
        + math.log((2.0 * length_m) / s)
        - 2.0
        + (s / length_m)
        - (s * s) / (4.0 * length_m * length_m)
    )
    if term <= 0:
        raise ValueError("Horizontal length_m too short relative to burial_depth_m and diameter.")
    return (rho_m / (2.0 * math.pi * length_m)) * term


def multi_anode_groundbed_resistance_ohm(
    soil_resistivity_ohm_cm: float,
    anode_count: int,
    length_m: float,
    diameter_m: float,
    spacing_m: float,
) -> float:
    """Sunde parallel vertical groundbed resistance (ohms) for N anodes spaced at S meters."""
    if anode_count < 1:
        raise ValueError("anode_count must be >= 1.")
    r_single = dwight_vertical_anode_resistance_ohm(soil_resistivity_ohm_cm, length_m, diameter_m)
    if anode_count == 1:
        return r_single
    if spacing_m <= 0:
        raise ValueError("spacing_m must be positive when anode_count > 1.")
    rho_m = soil_resistivity_ohm_cm / 100.0
    crowding = (rho_m / (math.pi * spacing_m)) * (math.log(0.656 * anode_count))
    return (r_single / anode_count) + (crowding / anode_count)


def dc_cable_voltage_drop_v(
    current_a: float,
    one_way_length_m: float,
    cross_section_mm2: float,
    temp_c: float = 20.0,
    is_loop: bool = False,
) -> float:
    """Copper CP cable DC voltage drop (V) using IEC 60228 annealed copper resistivity at 20 C."""
    if current_a < 0 or one_way_length_m <= 0 or cross_section_mm2 <= 0:
        raise ValueError("Invalid current, length, or cable cross-section.")
    rho_20 = 0.017241  # ohm * mm2 / m at 20 C
    alpha_20 = 0.00393
    rho_t = rho_20 * (1.0 + alpha_20 * (temp_c - 20.0))
    effective_length = one_way_length_m * (2.0 if is_loop else 1.0)
    resistance_ohm = (rho_t * effective_length) / cross_section_mm2
    return current_a * resistance_ohm


def shunt_current_a(millivolt_drop_mv: float, shunt_rating_ohm: float = 0.01) -> float:
    """Converts measured CP test-station shunt millivolt reading (mV) into DC current (A)."""
    if shunt_rating_ohm <= 0:
        raise ValueError("shunt_rating_ohm must be positive.")
    return (millivolt_drop_mv / 1000.0) / shunt_rating_ohm
