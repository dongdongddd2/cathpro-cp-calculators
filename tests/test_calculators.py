"""Unit tests for cathpro_cp engineering formulas."""

import unittest
from cathpro_cp import (
    ALLOY_LIBRARY,
    ZINC_RIBBON_PROFILES,
    dc_cable_voltage_drop_v,
    dwight_horizontal_ribbon_resistance_ohm,
    dwight_vertical_anode_resistance_ohm,
    multi_anode_groundbed_resistance_ohm,
    required_anode_mass_kg,
    shunt_current_a,
)


class TestCathProCalculators(unittest.TestCase):
    def test_anode_mass_dnv_hyal(self):
        cap = float(ALLOY_LIBRARY["HYAL_SEAWATER_DNV"]["capacity_ah_per_kg"])
        self.assertEqual(cap, 2000.0)
        mass = required_anode_mass_kg(4.5, 25.0, cap, utilization_factor=0.90)
        # (4.5 * 25 * 8760) / (0.9 * 2000) = 985500 / 1800 = 547.5 kg
        self.assertAlmostEqual(mass, 547.5, places=3)

    def test_dwight_vertical_and_multi(self):
        r1 = dwight_vertical_anode_resistance_ohm(2000.0, length_m=1.5, diameter_m=0.20)
        self.assertGreater(r1, 5.0)
        self.assertLess(r1, 15.0)
        r5 = multi_anode_groundbed_resistance_ohm(2000.0, 5, 1.5, 0.20, spacing_m=3.0)
        self.assertLess(r5, r1)
        self.assertGreater(r5, r1 / 5.0)

    def test_horizontal_ribbon_and_profiles(self):
        import math
        self.assertAlmostEqual(float(ZINC_RIBBON_PROFILES["ZR-01"]["unit_mass_kg_per_m"]), 3.570)
        self.assertAlmostEqual(float(ZINC_RIBBON_PROFILES["ZR-02"]["width_mm"]), 22.23)
        self.assertAlmostEqual(float(ZINC_RIBBON_PROFILES["ZR-03"]["unit_mass_kg_per_m"]), 0.893)
        # Verify Dwight (1936) formula matches exact Neumann image-wire integral within 0.0001 ohm
        rho_cm, length_m, d_m, depth_m = 1500.0, 100.0, 0.014, 1.0
        a_m, s_m = d_m / 2.0, 2.0 * depth_m
        exact_integral = ((rho_cm / 100.0) / (2.0 * math.pi * length_m)) * (
            (math.asinh(length_m / a_m) - math.sqrt(1.0 + (a_m / length_m) ** 2) + a_m / length_m)
            + (math.asinh(length_m / s_m) - math.sqrt(1.0 + (s_m / length_m) ** 2) + s_m / length_m)
        )
        rh = dwight_horizontal_ribbon_resistance_ohm(rho_cm, length_m=length_m, equiv_diameter_m=d_m, burial_depth_m=depth_m)
        self.assertAlmostEqual(rh, exact_integral, places=4)
        self.assertAlmostEqual(rh, 0.3076, places=4)

    def test_cable_drop_and_shunt(self):
        v_drop = dc_cable_voltage_drop_v(current_a=10.0, one_way_length_m=100.0, cross_section_mm2=16.0, temp_c=20.0)
        self.assertAlmostEqual(v_drop, 1.0775625, places=5)
        amps = shunt_current_a(12.5, shunt_rating_ohm=0.01)
        self.assertAlmostEqual(amps, 1.25, places=4)


if __name__ == "__main__":
    unittest.main()
