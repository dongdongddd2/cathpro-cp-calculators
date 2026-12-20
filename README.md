# cathpro-cp: Open Cathodic Protection Engineering Library

Zero-dependency Python library implementing core cathodic protection design formulas aligned with **DNV-RP-B401**, **NACE SP0169 / AMPP**, **ISO 15589**, and **H.B. Dwight (1936)** groundbed equations.

Maintained by **CathPro** (`JIAOZUO HUAYU MAGNESIUM CO., LTD.`, est. 2001, Jiaozuo, Henan, China):
- Official Engineering Hub & Datasheets: https://www.cathprocp.com
- Online Interactive CP Calculators: https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html
- Open CC-BY-4.0 Alloy & Anode Datasets: https://www.cathprocp.com/data/cathodic-protection-open-engineering-datasets.html
- Source Repository: https://github.com/dongdongddd2/cathpro-cp-calculators

## Features
1. `required_anode_mass_kg`: DNV-RP-B401 / NACE SP0169 total net sacrificial anode mass from mean current demand, design life, electrochemical capacity (`Ah/kg`), and utilization factor (`u`).
2. `dwight_vertical_anode_resistance_ohm`: H.B. Dwight single vertical cylindrical anode-to-earth resistance.
3. `multi_anode_groundbed_resistance_ohm`: Sunde parallel groundbed resistance with mutual interference crowding factor.
4. `dc_cable_voltage_drop_v`: Copper conductor DC loop resistance and voltage drop with temperature compensation.
5. `shunt_current_a`: Field test-station calibrated shunt current conversion from millivolt drop.
6. Built-in reference alloy constants (`ALLOY_LIBRARY`) including DNV-RP-B401 `HYAL` Al-Zn-In seawater/mud design capacities (alloy material certified under DNV Type Approval Certificate `TAS0000505`), `ASTM B418 Type II` zinc ribbon (`740 Ah/kg`), `ASTM B418 Type I` marine zinc (`780 Ah/kg`), and `ASTM B843 M1C` high-potential magnesium (`1,100 Ah/kg` at 50% efficiency).

## Quick Start
```python
from cathpro_cp import (
    ALLOY_LIBRARY,
    required_anode_mass_kg,
    dwight_vertical_anode_resistance_ohm,
    dc_cable_voltage_drop_v,
)

hyal = ALLOY_LIBRARY["HYAL_SEAWATER_DNV"]
mass_kg = required_anode_mass_kg(
    mean_current_a=4.5,
    design_life_years=25.0,
    capacity_ah_per_kg=hyal["capacity_ah_per_kg"],
    utilization_factor=0.90,
)
print(f"Required net HYAL alloy mass: {mass_kg:.1f} kg")
```

Run the Python unit tests:
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## Node.js anode sizing (`sizing.js`)

Estimate the active alloy mass for a marine structure or compare current output and capacity for a buried magnesium anode. Run the calculations locally with Node.js or use the [CathPro calculator](https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html). The calculations require no external packages.

### Buried anodes

For one isolated, slender, vertical package, the Dwight approximation gives the resistance to remote earth in uniform soil.

```text
R = ρ / (2πL) × [ln(8L/D) − 1]
I_unit = ΔE / R
I_mean = area × (exposed percent / 100) × bare current density / 1000
```

Use Ω·m and metres in the resistance equation. The function accepts Ω·cm and millimetres and converts them internally. Enter the effective driving voltage under load in volts and the current density in mA/m². The package dimensions refer to the backfill envelope.

```js
const {soil} = require('./sizing.js');
console.log(soil({
  areaM2: 1200, exposedPct: 3, bareMaM2: 15, years: 20,
  rhoOhmCm: 3500, lengthMm: 864, diameterMm: 191,
  drivingV: 0.90, ahKg: 1100, utilization: 0.85, activeKg: 7.7
}));
```

This example gives 16.69 Ω and 53.9 mA per anode. A 0.54 A demand requires 11 units for current output and 14 for capacity. The larger count governs the estimate. Check lead and connection losses, mutual resistance, coating deterioration, spacing and potential distribution separately.

### Marine anodes

Use a mean current density that already accounts for the coating and the exposure period. Only active alloy contributes to capacity. Exclude steel inserts, leads and packaging.

```text
I_mean (A) = area (m²) × mean current density (mA/m²) / 1000
M (kg) = I_mean × 8760 × years / (capacity in Ah/kg × utilization)
Count by mass = ceiling(M / active kg per anode)
```

```js
const {capacity} = require('./sizing.js');
console.log(capacity({
  areaM2: 2800, meanMaM2: 22, years: 5,
  ahKg: 2000, utilization: 0.85, activeKg: 16
}));
```

The example requires 1,587.11 kg of active alloy, or 100 units by mass. Check initial and final current output, anode geometry, temperature and placement before specifying quantities. The example inputs are illustrative. A qualified engineer should confirm the project design.

[DNV certificate TAS0000505](https://approvalfinder.dnv.com/api/approval/document?id=TAS0000505) covers HYAL Al-Zn-In sacrificial anode material only. Page 2 gives 2,000 Ah/kg for seawater up to 30 °C. The 12-month test average of 2,441 Ah/kg serves a different purpose and is excluded from the example. See [DNV-RP-B401](https://www.dnv.com/energy/standards-guidelines/dnv-rp-b401-cathodic-protection-design/) for the full design procedure.

Run `node test.js` to check the examples, unit conversions, rounding and invalid inputs.

### Related tools

- [Prepackaged magnesium anode dimensions](https://www.cathprocp.com/prepackaged-magnesium-anodes.html)
- [20GP shipping weight and pallet calculator](https://www.cathprocp.com/tools/anode-weight-container-calculator.html)
- [Technical resources](https://www.cathprocp.com/technical-resources.html)

---

## MCP Server (`cathpro-cp-mcp`)

<!-- mcp-name: io.github.dongdongddd2/cathpro-cp-mcp -->

Zero-dependency **Model Context Protocol (MCP)** server (`io.github.dongdongddd2/cathpro-cp-mcp`, distributed on PyPI inside `cathpro-cp` v0.2.0 and also available as a Node.js script) providing AI assistants and EPC procurement agents deterministic access to:
1. `180` verified CathPro sacrificial & ICCP anode SKUs (dimensions, net/gross mass, alloy standards, live URLs, and datasheet PDFs).
2. Standards-based cathodic protection engineering calculations (`DNV-RP-B401`, `NACE SP0169`, `H.B. Dwight 1936`, `IEC 60228`).
3. Built-in compliance guardrails (`DNV TAS0000505` `HYAL` alloy material scope and US magnesium `FOB Qingdao / EXW` trade rule).

### Quick Configuration (Claude Desktop / Cursor `mcp.json`)

Via Python / `uvx` (recommended, published on PyPI):
```json
{
  "mcpServers": {
    "cathpro-cp": {
      "command": "uvx",
      "args": ["cathpro-cp"]
    }
  }
}
```

Or run locally with Node.js:
```json
{
  "mcpServers": {
    "cathpro-cp": {
      "command": "node",
      "args": ["bin/cathpro-cp-mcp.js"]
    }
  }
}
```

### Verification & Publish
- Test Python library + MCP server: `PYTHONPATH=src python3 -m unittest discover -s tests -v`
- Test Node.js MCP server: `node test/test_mcp_rpc.js`
- Publish to Official MCP Registry: `mcp-publisher login github && mcp-publisher publish`

---

## Open 3D CAD Library (`cad-library-30-molds/`)

- **`3D_STEP/`**: 30 ISO 10303-21 AP203 B-Rep solid models (`.step`, millimeter units) covering flagship flush-mounted, stand-off, subsea bracelet, magnesium, and zinc ribbon anode molds.
- **`2D_DXF/`**: 30 AutoCAD-compatible 2D orthogonal + cross-section blocks (`.dxf`, layered `ANODE_BODY`, `STEEL_CORE`, `DIMENSIONS`, `TITLEBLOCK`).
- **`CAD_CATALOG_INDEX_30_MOLDS.csv`** & **`README_CAD_LIBRARY.md`**: Complete dimensional and alloy scope index.

## Unlocked Excel Sizing & Cross-Reference Workbooks (`excel-workbooks/`)

1. `CathPro_DNV_RP_B401_Offshore_Jacket_OSW_Anode_Calculator_2026.xlsx` — Offshore jacket & wind-foundation `DNV-RP-B401` sizing + MTO export.
2. `CathPro_DNV_RP_F103_Subsea_Bracelet_Anode_Calculator_2026.xlsx` — Subsea pipeline bracelet `DNV-RP-F103` sizing, spacing & PU infill.
3. `CathPro_IMPA67_MIL18001L_Marine_US_DutyFree_CrossRef_2026.xlsx` — `IMPA Chapter 67` & `MIL-DTL-18001L` marine anode cross-reference.
4. `CathPro_NACE_SP0169_Buried_Pipeline_Mg_ZnRibbon_Calculator_2026.xlsx` — Buried pipeline `NACE SP0169` Dwight magnesium & AC-mitigation zinc ribbon sizing.

All workbooks are unlocked with visible live formulas. `DNV TAS0000505` covers `HYAL` Al-Zn-In alloy material only (`2,000 Ah/kg` seawater design capacity; `1,500 Ah/kg` seabed mud).

CathPro · Jiaozuo Huayu Magnesium Co., Ltd. · [sales@cathprocp.com](mailto:sales@cathprocp.com) · [WhatsApp](https://wa.me/8615978781890)
