"""cathpro_cp: Standards-based cathodic protection calculations."""

from .calculators import (
    ALLOY_LIBRARY,
    ZINC_RIBBON_PROFILES,
    dc_cable_voltage_drop_v,
    dwight_horizontal_ribbon_resistance_ohm,
    dwight_vertical_anode_resistance_ohm,
    multi_anode_groundbed_resistance_ohm,
    required_anode_mass_kg,
    shunt_current_a,
)

__version__ = "0.2.0"
__all__ = [
    "ALLOY_LIBRARY",
    "ZINC_RIBBON_PROFILES",
    "required_anode_mass_kg",
    "dwight_vertical_anode_resistance_ohm",
    "dwight_horizontal_ribbon_resistance_ohm",
    "multi_anode_groundbed_resistance_ohm",
    "dc_cable_voltage_drop_v",
    "shunt_current_a",
]
