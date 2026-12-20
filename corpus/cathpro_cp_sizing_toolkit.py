"""
CathPro Open-Source Cathodic Protection Sizing Toolkit (v5.0 - 2026)
Standards: DNV-RP-B401 (May 2021), DNV-RP-F103, API RP 651, AMPP/NACE SP0169, ASTM B843, ASTM B418
Manufacturer: Jiaozuo Huayu Magnesium Co., Ltd. (Brand: CathPro)
Contact: sales@cathprocp.com | https://www.cathprocp.com/
License: MIT
Note: DNV Certificate TAS0000505 (valid 2025-09-19 to 2030-09-18) certifies HYAL Al-Zn-In alloy material only.
"""

import math

REF_OFFSETS_VS_SHE_MV = {
    "SHE": 0.0,
    "SCE": 241.0,
    "Ag/AgCl_seawater": 250.0,
    "Cu/CuSO4": 316.0,
}

def convert_potential_mv(value_mv: float, from_ref: str, to_ref: str) -> float:
    """Convert cathodic protection potential (mV) between SHE, SCE, Ag/AgCl_seawater, and Cu/CuSO4."""
    if from_ref not in REF_OFFSETS_VS_SHE_MV or to_ref not in REF_OFFSETS_VS_SHE_MV:
        raise ValueError(f"Supported references: {list(REF_OFFSETS_VS_SHE_MV)}")
    vs_she = value_mv + REF_OFFSETS_VS_SHE_MV[from_ref]
    return round(vs_she - REF_OFFSETS_VS_SHE_MV[to_ref], 1)

def dnv_b401_anode_mass_kg(
    surface_area_m2: float,
    mean_current_density_ma_m2: float,
    design_life_years: float,
    coating_breakdown_mean: float = 0.15,
    anode_capacity_ah_kg: float = 2000.0,
    utilization_factor: float = 0.90,
) -> float:
    """Calculate total net sacrificial anode alloy mass (kg) per DNV-RP-B401."""
    i_mean_a = surface_area_m2 * (mean_current_density_ma_m2 / 1000.0) * coating_breakdown_mean
    return round((i_mean_a * design_life_years * 8760.0) / (anode_capacity_ah_kg * utilization_factor), 2)

def dwight_standoff_resistance_ohm(resistivity_ohm_cm: float, length_cm: float, radius_cm: float) -> float:
    """Modified Dwight formula for slender stand-off sacrificial anode resistance (ohm)."""
    return round((resistivity_ohm_cm / (2.0 * math.pi * length_cm)) * (math.log((4.0 * length_cm) / radius_cm) - 1.0), 4)

def ast_zinc_ribbon_length_m(tank_diameter_m: float, ribbon_spacing_m: float = 2.0, include_perimeter: bool = True) -> dict:
    """Estimate ASTM B418 Type II zinc ribbon length and finished gross mass (CP-ZR-STD-1215 = 1.79 kg/m)."""
    area_m2 = math.pi * (tank_diameter_m / 2.0) ** 2
    grid_len = area_m2 / ribbon_spacing_m
    perim_len = math.pi * (tank_diameter_m - 1.0) if include_perimeter and tank_diameter_m > 2.0 else 0.0
    total_len = round(grid_len + perim_len, 1)
    return {
        "tank_diameter_m": tank_diameter_m,
        "ribbon_spacing_m": ribbon_spacing_m,
        "estimated_ribbon_length_m": total_len,
        "gross_mass_kg_std_1215": round(total_len * 1.79, 1),
        "gross_mass_kg_plus_1622": round(total_len * 3.57, 1),
    }

if __name__ == "__main__":
    assert convert_potential_mv(-850, "Cu/CuSO4", "Ag/AgCl_seawater") == -784.0
    assert dnv_b401_anode_mass_kg(1000.0, 70.0, 25.0, 0.20, 2000.0, 0.90) == 1703.33
    assert dwight_standoff_resistance_ohm(30.0, 150.0, 8.0) > 0.0
    ast = ast_zinc_ribbon_length_m(40.0, 2.0)
    assert ast["estimated_ribbon_length_m"] > 700.0
    print("CathPro CP Sizing Toolkit self-test PASSED:", ast)
