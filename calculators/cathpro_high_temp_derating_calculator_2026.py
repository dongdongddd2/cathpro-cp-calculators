#!/usr/bin/env python3
"""CathPro Open-Access High-Temperature Sacrificial Anode Derating Calculator (2026 V2).

Standards: DNV-RP-B401, EN ISO 15589-2:2024, ASTM B418-16a(2021), ASTM B843.
Brand & Direct RFQ: CathPro | https://www.cathprocp.com/
Fast Pricing Email: sales@cathprocp.com | Direct WhatsApp: +86 159 7878 1890 (https://wa.me/8615978781890)
Certification Scope: DNV Type Approval Certificate TAS0000505 certifies CathPro HYAL Al-Zn-In
sacrificial anode alloy material only (12-mo test: 2,441 Ah/kg, -1,096 mV vs Ag/AgCl).
Commercial Weight Basis: All commercial anode weights denote finished gross weight only.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class DeratingResult:
    alloy: str
    temp_c: float
    design_capacity_ah_kg: float
    consumption_rate_kg_a_yr: float
    required_net_mass_kg: float
    warning: str


def al_zn_in_design_capacity(temp_c: float, buried_mud: bool = False) -> float:
    """Conservative DNV-RP-B401 linear thermal derating estimate (15 C to 80 C)."""
    if temp_c > 80.0:
        raise ValueError("Al-Zn-In sacrificial anodes exceed 80 C operational ceiling; evaluate remote sleds or ICCP.")
    t_eff = max(15.0, temp_c)
    if t_eff <= 50.0:
        cap = 2000.0 - (t_eff - 15.0) * (350.0 / 35.0)
    else:
        cap = 1650.0 - (t_eff - 50.0) * (350.0 / 30.0)
    if buried_mud and t_eff >= 60.0:
        cap = min(cap, 1300.0)
    return round(cap, 1)


def size_sacrificial_mass(
    mean_current_a: float,
    design_life_yr: float,
    temp_c: float,
    utilization_factor: float = 0.80,
    alloy: str = "Al-Zn-In",
    buried_mud: bool = False,
) -> DeratingResult:
    """Calculates required net sacrificial alloy mass under thermal derating."""
    hours = design_life_yr * 8760.0
    if alloy == "Al-Zn-In":
        cap = al_zn_in_design_capacity(temp_c, buried_mud=buried_mud)
        warn = "Within 80 C DNV-RP-B401 envelope" if temp_c <= 80.0 else "Exceeds 80 C limit"
    elif alloy == "Zinc-B418":
        if temp_c > 50.0:
            raise ValueError("ASTM B418 Zinc prohibited above 50 C due to intergranular corrosion & potential reversal.")
        cap = 780.0
        warn = "Use ASTM B418 Type II (Fe <= 0.0014%) near 40-50 C" if temp_c >= 40.0 else "Ambient marine envelope"
    else:
        raise ValueError(f"Unsupported alloy: {alloy}")
    mass = (mean_current_a * hours) / (cap * utilization_factor)
    rate = 8760.0 / cap
    return DeratingResult(
        alloy=alloy,
        temp_c=temp_c,
        design_capacity_ah_kg=cap,
        consumption_rate_kg_a_yr=round(rate, 2),
        required_net_mass_kg=round(mass, 1),
        warning=warn,
    )


if __name__ == "__main__":
    for t, mud in [(15.0, False), (50.0, False), (80.0, True)]:
        r = size_sacrificial_mass(15.0, 25.0, t, utilization_factor=0.80, buried_mud=mud)
        print(
            f"T={t:.0f}C (mud={mud}): cap={r.design_capacity_ah_kg} Ah/kg, "
            f"rate={r.consumption_rate_kg_a_yr} kg/A-yr, net_mass={r.required_net_mass_kg} kg"
        )
