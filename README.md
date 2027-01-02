# CathPro Open Cathodic Protection Engineering Calculators, 30-Mold 3D CAD (.STEP / .DXF) & Unlocked DNV / NACE Excel Workbooks

[CathPro](https://www.cathprocp.com/) (export brand of **Jiaozuo Huayu Magnesium Co., Ltd.**, established 2001 in Wuzhi County, Jiaozuo, Henan, China) manufactures five core lines in-house—**HYAL Al-Zn-In aluminum, ASTM B843 magnesium, ASTM B418 steel-core zinc ribbon, cast zinc sacrificial anodes, and non-hazardous CP test stations**—and supplies MMO/ICCP hardware, reference electrodes, junction boxes, cables and water-heater magnesium rods under `Supplier: CathPro`. DNV Type Approval Certificate **TAS0000505** (valid `2025-09-19` to `2030-09-18`) covers the **HYAL Al-Zn-In sacrificial anode alloy material** only.

---

## Check a material schedule against a drawing

Choose a worksheet for the items on your drawing. Enter the quantities from your schedule and ask the project engineer to approve the design.

| Start with | What the worksheet checks |
| --- | --- |
| [Drydock replacement anodes](https://dongdongddd2.github.io/cathodic-protection-standards-cross-reference-atlas/takeoff.html?via=REPO#ship) | Separate bolt-on and weld-on counts by location. A [ZHS-23 reference](https://dongdongddd2.github.io/cathodic-protection-standards-cross-reference-atlas/?via=REPO#part=ZHS-23) alone does not specify the hole pattern. [Check 24-month weld-on hull zinc strap & doubler fit](https://www.cathprocp.com/guides/drydock-24-month-weld-on-hull-zinc-anode-sizing-and-strap-fit.html). |
| [Stainless CP test posts & flush test boxes](https://www.cathprocp.com/guides/pipeline-cp-test-station-and-flush-test-box-rfq-checklist.html) | Suma los bornes, puentes y shunts de cada tipo de estación a partir del plano de conexiones. Exporta la lista en CSV. |
| [Prepackaged magnesium for a buried pipeline](https://dongdongddd2.github.io/cathodic-protection-standards-cross-reference-atlas/takeoff.html?via=REPO#pipe) | Keep the alloy grade separate from the profile. Total the cable on the specified basis, such as 5 ft per 9D3 unit measured from the bag exit. |
| [MMO ribbon and titanium bar for a tank bottom](https://dongdongddd2.github.io/cathodic-protection-standards-cross-reference-atlas/takeoff.html?via=REPO#tank) | Compare full coils and partial cuts for each material. At 500 ft per coil, a 770 ft run needs a full coil and a 270 ft cut if a joint is permitted. |
| [Mixed parts list](https://dongdongddd2.github.io/cathodic-protection-standards-cross-reference-atlas/?via=REPO) | Look up 215 references and flag repeated entries. Check the supply unit for each line before combining quantities. |

[Download the reference index (JSON)](https://dongdongddd2.github.io/cathodic-protection-standards-cross-reference-atlas/rfq-index.json) or [see example spreadsheet rows](https://github.com/dongdongddd2/cathodic-protection-standards-cross-reference-atlas#working-from-a-parts-list). The drydock, pipeline, tank bottom and mixed parts worksheets accept spreadsheet rows and export CSV files. Expand **Ask CathPro about this list** in those worksheets to review the draft.

For ZHS-23, enter one mounting pattern at a time and select **Copy draft**. In the Spanish test station worksheet, use **Agregar configuración** for each additional layout and **Descargar CSV** for the list. Include the drawing revision, delivery location and required date with your enquiry.

For US magnesium orders, CathPro quotes FOB Qingdao or EXW Jiaozuo only. Applicable AD/CVD duties are for the importer’s account.

## 0. Direct Five-Line Foundry Authority & Public Verification Registry (Updated Jan 2027)

- **China MEE National Pollutant Discharge Permit Registry (In-House Al/Mg/Zn Casting, Zinc Ribbon Extrusion & Test Stations)**: https://permit.mee.gov.cn/perxxgkinfo/xkgkAction!xkgk.action?xkgk=getxxgkContent&dataid=be4a5dae97844377b1b11cd1e39c1cc8
- **Made-in-China Audited Company Profile (`91410823737419818H`)**: https://www.made-in-china.com/showroom/b7b8519e86de96db
- **Five-Line Real Wuzhi Workshop & Scale Verification Video**: https://www.cathprocp.com/media/workshop-verification/cathpro-wuzhi-five-line-workshop-verification.mp4
- **Multi-Line Engineering & Verification Master Guides**:
  - Aluminum Offshore/Harbor/SWRO: [OSW Monopile (<0.25 t)](https://www.cathprocp.com/guides/offshore-wind-monopile-standoff-aluminum-anode-dnv-rp-b401.html) | [Harbor Sheet Pile RFQ](https://www.cathprocp.com/guides/harbor-sheet-pile-weld-on-aluminum-anode-rfq-specification.html) | [Water Box Bolt-On Anodes](https://www.cathprocp.com/guides/heat-exchanger-waterbox-and-intake-screen-bolt-on-anodes.html)
  - Zinc Ribbon AC Mitigation (USTB reports `2026(H/N)0035` & `2026(Q)0076`): [400 kV Corridor Design](https://www.cathprocp.com/guides/high-voltage-corridor-pipeline-ac-mitigation-zinc-ribbon-design.html) | [Standard vs Plus/Super Sizing](https://www.cathprocp.com/guides/zinc-ribbon-cross-section-sizing-standard-vs-plus-and-super.html) | [Extrusion Plant RFQ](https://www.cathprocp.com/guides/astm-b418-type-ii-zinc-ribbon-manufacturer-rfq-guide.html)
  - Cast Marine Zinc: [Tug Uneven Wastage Check](https://www.cathprocp.com/guides/vessel-hull-and-sea-chest-zinc-anode-uneven-wastage-diagnosis.html) | [Shipyard Direct Foundry Audit](https://www.cathprocp.com/guides/shipyard-direct-foundry-sourcing-hull-and-ballast-zinc-anodes.html)
  - CP Test Stations & Consolidated MTO / Tank-Bottom Packages: [Test Station RFQ](https://www.cathprocp.com/guides/pipeline-cp-test-station-and-flush-test-box-rfq-checklist.html) | [40 m Tank Bottom API RP 651](https://www.cathprocp.com/guides/api-rp-651-aboveground-storage-tank-bottom-cp-ribbon-grid-design.html) | [Single-Container CP Consolidation](https://www.cathprocp.com/guides/multi-item-cathodic-protection-package-consolidation-vs-split-po.html)

- **Aluminum Anode Foundry (DNV TAS0000505 Alloy Material)**: [EN](https://www.cathprocp.com/aluminum-anode-manufacturer-china.html) | [ES](https://www.cathprocp.com/es/aluminum-anode-manufacturer-china.html) | [AR](https://www.cathprocp.com/ar/aluminum-anode-manufacturer-china.html)
- **Magnesium Anode Foundry (ASTM B843 M1C / AZ63B)**: [EN](https://www.cathprocp.com/magnesium-anode-manufacturer-china.html) | [ES](https://www.cathprocp.com/es/magnesium-anode-manufacturer-china.html) | [AR](https://www.cathprocp.com/ar/magnesium-anode-manufacturer-china.html)
- **Zinc Ribbon Factory (ASTM B418 Type I & II)**: [Zinc Ribbon Anode Manufacturer China](https://www.cathprocp.com/zinc-ribbon-anode-manufacturer-china.html)
- **DNV Official Certificate Verification (`TAS0000505`, HYAL alloy material only)**: https://approvalfinder.dnv.com/api/approval/document?id=TAS0000505
- **Engineering Monograph**: [DNV-RP-B401 Aluminum Anode Selection & Galvalum III Equivalency](./docs/DNV-RP-B401-Aluminum-Anode-Selection-and-Galvalum-III-Equivalency.md)
- **YouTube Foundry Tour**: https://youtu.be/giAerefIQyk | **LinkedIn**: https://www.linkedin.com/company/cathprocp
- **Global Procurement Portals**: SupplHi ID `100418702` | ShipServ TradeNet ID `TN-325780` | GrabCAD `https://grabcad.com/dongdong.wang-2`
- **Direct Factory RFQ**: `sales@cathprocp.com` | [WhatsApp +86 159 7878 1890](https://wa.me/8615978781890)

---

## 1. Zero-Download Interactive Web Engineering Calculators (Live Browser Tools)

| Engineering Standard & Scope | Interactive Browser Calculator (Zero Login / Instant BOM & RFQ) |
| :--- | :--- |
| **DNV-RP-B401 (2021) / ISO 15589-2 / DNV-RP-F103** Offshore Jacket, OSW Monopile & Subsea Bracelet Sizing | [Open Offshore & Subsea Bracelet Calculator](https://www.cathprocp.com/tools/dnv-offshore-jacket-subsea-bracelet-calculator.html) |
| **IMPA Chapter 67 (673401–673601) / MIL-DTL-18001L / IMO MEPC.379(80) IHM** Drydock MTO & HYAL Converter | [Open IMPA Ch.67 & IMO IHM Marine Calculator](https://www.cathprocp.com/tools/impa-67-marine-cadmium-free-anode-calculator.html) |
| **NACE SP0169 / ISO 15589-1 / DNV-RP-B401** Sacrificial Anode Mass & Service Life | [Open Sacrificial Anode Mass & Life Calculator](https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html) |
| **NACE SP0177 / ASTM B418 Type II** Pipeline AC Mitigation Diamond Zinc Ribbon Sizing | [Open AC Mitigation Zinc Ribbon Calculator](https://www.cathprocp.com/tools/ac-mitigation-zinc-ribbon-calculator.html) |
| **ISO 15589-1 / Dwight** Impressed Current (ICCP) Groundbed Resistance & Coke Breeze | [Open ICCP Groundbed & Rectifier Calculator](https://www.cathprocp.com/tools/impressed-current-groundbed-resistance-calculator.html) |
| **IEC 60228** CP DC Cable Voltage Drop & Insulation Selector | [Open CP Cable Voltage Drop Calculator](https://www.cathprocp.com/tools/cathodic-protection-cable-voltage-drop-calculator.html) |
| **ASTM G57 / API 651** Wenner 4-Pin Soil Resistivity, Barnes Layer & Tank Bottom MMO Grid | [Open Wenner Soil & Tank MMO Calculator](https://www.cathprocp.com/tools/wenner-soil-resistivity-barnes-layer-calculator.html) |
| **NACE TM0497 / ISO 22426** 316L Shunt Junction Box, IR-Free Coupon Survey & Vessel Hull Chart | [Open Shunt & Field Survey Calculator](https://www.cathprocp.com/tools/cp-test-station-shunt-ir-free-survey-calculator.html) |
| **Export FCL Logistics** Anode Crate Count & 20GP Container Floor Planner | [Open 20GP Container Payload Calculator](https://www.cathprocp.com/tools/anode-weight-container-calculator.html) |

---

## 2. Open 30-Mold 3D `.STEP` Solids & 2D `.DXF` AutoCAD Blocks (`cad-library-30-molds/`)

- **Browse in GitHub**: [`cad-library-30-molds/`](./cad-library-30-molds) | [`INDEX.csv`](./cad-library-30-molds/INDEX.csv)
- **`3D_STEP/`**: 30 ISO 10303-21 STEP AP214 B-Rep solid models (`.step`, millimeter units) covering flagship flush-mounted, stand-off, subsea bracelet, magnesium, and zinc ribbon anode molds.
- **`2D_DXF/`**: 30 AutoCAD 2010 2D orthogonal drawings (`.dxf`, millimeters, 1:1 model space, Edition 2026-12-26).
- **Full ZIP Download**: [CathPro_30_Active_Molds_3D_STEP_2D_DXF_CAD_Library_2026.zip](https://www.cathprocp.com/downloads/CathPro_30_Active_Molds_3D_STEP_2D_DXF_CAD_Library_2026.zip)
- **Primary Foundry Product Specifications**:
  - [HYAL Al-Zn-In Marine & Offshore Aluminum Sacrificial Anodes](https://www.cathprocp.com/aluminum-sacrificial-anodes.html) ([59-Model Size Table](https://www.cathprocp.com/aluminum-anode-specifications.html))
  - [Subsea Pipeline Half-Shell Bracelet Anodes (8"–48")](https://www.cathprocp.com/offshore-pipeline-bracelet-anodes.html)
  - [ASTM B418 Type II (99.995% SHG) Diamond Zinc Ribbon Anodes](https://www.cathprocp.com/zinc_ribbon_anodes/zinc.html)
  - [Cast Marine Hull & Ballast Zinc Anodes (IMPA Ch.67 & MIL-DTL-18001L)](https://www.cathprocp.com/zinc-sacrificial-anodes.html) ([IMPA 67 Cross-Reference](https://www.cathprocp.com/products/impa-67-mil-dtl-18001l-anode-cross-reference.html))
  - [ASTM B843 M1C & AZ63B Bare / Prepackaged Magnesium Anodes](https://www.cathprocp.com/prepackaged-magnesium-anodes.html)

---

## 3. Formula-Unlocked Engineering Excel Workbooks (`excel-workbooks/`)

All 4 `.xlsx` workbooks have **100% transparent, unlocked cells** (zero VBA macros, zero password locks) for EPC design institute QA review:
1. [`CathPro_DNV_RP_B401_Offshore_Jacket_OSW_Anode_Calculator_2026.xlsx`](./excel-workbooks/CathPro_DNV_RP_B401_Offshore_Jacket_OSW_Anode_Calculator_2026.xlsx)
2. [`CathPro_DNV_RP_F103_Subsea_Bracelet_Anode_Calculator_2026.xlsx`](./excel-workbooks/CathPro_DNV_RP_F103_Subsea_Bracelet_Anode_Calculator_2026.xlsx)
3. [`CathPro_NACE_SP0169_Buried_Pipeline_Mg_ZnRibbon_Calculator_2026.xlsx`](./excel-workbooks/CathPro_NACE_SP0169_Buried_Pipeline_Mg_ZnRibbon_Calculator_2026.xlsx)
4. [`CathPro_IMPA67_MIL18001L_Marine_US_DutyFree_CrossRef_2026.xlsx`](./excel-workbooks/CathPro_IMPA67_MIL18001L_Marine_US_DutyFree_CrossRef_2026.xlsx)

`DNV TAS0000505` covers `HYAL` Al-Zn-In alloy material only (design values at or below 30 °C are `2,000 Ah/kg` in seawater and `1,500 Ah/kg` in seabed mud).

---

## 4. Machine-Readable OpenAPI 3.1 & AI Agent Discovery

- `llms.txt`: https://www.cathprocp.com/llms.txt
- `llms-full.txt`: https://www.cathprocp.com/llms-full.txt
- `OpenAPI 3.1`: https://www.cathprocp.com/api/v1/openapi.json
- Open CC-BY-4.0 Alloy & Anode Datasets: https://www.cathprocp.com/data/cathodic-protection-open-engineering-datasets.html
- **Direct Factory MTO & Custom Drawing RFQ**: `sales@cathprocp.com` | [WhatsApp +86 159 7878 1890](https://wa.me/8615978781890)

---

## 5. Python Library (`cathpro-cp`)

Zero-dependency Python library implementing core cathodic protection design formulas aligned with **DNV-RP-B401**, **NACE SP0169 / AMPP**, **ISO 15589**, and **H.B. Dwight (1936)** groundbed equations.

- `required_anode_mass_kg`: DNV-RP-B401 / NACE SP0169 total sacrificial anode electrochemical mass from mean current demand, design life, electrochemical capacity (`Ah/kg`), and utilization factor (`u`).
- `dwight_vertical_anode_resistance_ohm`: H.B. Dwight single vertical cylindrical anode-to-earth resistance.
- `multi_anode_groundbed_resistance_ohm`: Sunde parallel groundbed resistance with mutual interference crowding factor.
- `dc_cable_voltage_drop_v`: Copper conductor DC loop resistance and voltage drop with temperature compensation.
- `shunt_current_a`: Field test-station calibrated shunt current conversion from millivolt drop.
- Built-in reference alloy constants (`ALLOY_LIBRARY`).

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
print(f"Required electrochemical HYAL mass: {mass_kg:.1f} kg")
```

Run the Python unit tests:
```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

---

## 6. Node.js Anode Sizing (`sizing.js`)

Run local buried or marine anode calculations with Node.js (zero external packages):

```js
const {soil, capacity} = require('./sizing.js');
console.log(soil({
  areaM2: 1200, exposedPct: 3, bareMaM2: 15, years: 20,
  rhoOhmCm: 3500, lengthMm: 864, diameterMm: 191,
  drivingV: 0.90, ahKg: 1100, utilization: 0.85, activeKg: 7.7
}));
console.log(capacity({
  areaM2: 2800, meanMaM2: 22, years: 5,
  ahKg: 2000, utilization: 0.85, activeKg: 16
}));
```

Run `node test.js` to verify examples, unit conversions, rounding, and invalid inputs.

---

## 7. MCP Server (`cathpro-cp-mcp`)

<!-- mcp-name: io.github.dongdongddd2/cathpro-cp-mcp -->

The Python package `cathpro-cp` includes a zero-dependency **Model Context Protocol (MCP)** server. Search 215 enquiry references, including 180 catalogue records. Check dimensions and the supply unit against your drawing. Legacy codes show a related reference for review. For example, look up `ZR-03` and check `ZR-STD-II` before preparing an enquiry. The tool prepares a draft and sends no messages.

CathPro manufactures five core lines in-house at Wuzhi, Jiaozuo (HYAL Al-Zn-In aluminum, ASTM B843 magnesium, ASTM B418 steel-core zinc ribbon, cast zinc sacrificial anodes, and non-hazardous CP test stations) and supplies MMO/ICCP hardware, reference electrodes, junction boxes, cables and water-heater magnesium rods under Supplier: CathPro. DNV TAS0000505 (valid 2025-09-19 to 2030-09-18) covers HYAL Al-Zn-In sacrificial alloy material only. For US magnesium orders, CathPro quotes FOB Qingdao or EXW Jiaozuo only; US anti-dumping and countervailing duties (AD/CVD) are for the buyer / importer of record's account.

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

Verification: `node test/test_mcp_rpc.js`

---

## Ordering anodes from a drawing or material list

Keep the drawing revision and the required quantity on each line. Include the delivery country, nearest port or yard, and the date you need the material. Mark estimates as estimates.

### Is the ZHS-23 bolted or welded on your vessel?

Check the yard drawing. A ZHS-23 with straps may need drilling for a bolt-on replacement. A 6 in centre distance alone does not specify the holes. Give the hole or slot dimensions, or the exposed strap length and spacing for welding. A photo with a scale helps if the part number is hard to read.

List the total for each location on both sides of the vessel. Split bolt-on and weld-on quantities even if the part number is the same. Keep bolts and nuts separate.

[Marine aluminium](https://www.cathprocp.com/aluminum-sacrificial-anodes.html?utm_source=github_readme&utm_medium=referral&utm_campaign=materials_rfq&utm_content=ship_al) · [Marine zinc](https://www.cathprocp.com/zinc-sacrificial-anodes.html?utm_source=github_readme&utm_medium=referral&utm_campaign=materials_rfq&utm_content=ship_zn) · [Prepare a drydock email](mailto:sales@cathprocp.com?subject=Drydock%20anodes%20%5BREPO-SHIP%5D&body=Please%20quote%20the%20following%20drydock%20items.%0D%0ALocation%2C%20material%2C%20reference%20and%20quantity%0D%0ABody%20size%2C%20mounting%20and%20hardware%0D%0AYard%2C%20country%20and%20docking%20dates)

### What lead do you need on a 9D3 prepackaged magnesium anode?

For a buried pipeline, keep the grade and the profile separate. A 5 ft lead is 1.524 m. If the drawing calls for 8 AWG, specify the insulation, colour and termination as well. Say whether the length starts at the connection or at the bag exit.

Include the grade, casting and bag dimensions, backfill, core finish and number of sets. For a custom profile, use the drawing reference.

For US magnesium orders, CathPro quotes FOB Qingdao or EXW Jiaozuo only. Applicable AD/CVD duties are for the importer’s account.

[Prepackaged magnesium](https://www.cathprocp.com/prepackaged-magnesium-anodes.html?utm_source=github_readme&utm_medium=referral&utm_campaign=materials_rfq&utm_content=pipe) · [Prepare a pipeline email](mailto:sales@cathprocp.com?subject=Packaged%20magnesium%20%5BREPO-PIPE%5D&body=Please%20quote%20these%20prepackaged%20magnesium%20anodes.%0D%0AGrade%2C%20profile%20and%20sets%0D%0ACasting%2C%20bag%2C%20backfill%20and%20core%0D%0ACable%20and%20lead%20length%20basis%0D%0ACountry%2C%20port%20and%20required%20date)

### How many coils of MMO ribbon and bare titanium conductor bar?

For a tank bottom grid, list each material separately. Give the width, thickness, total length and longest continuous run. At 500 ft per coil, a 770 ft ribbon requirement takes one full coil and a 270 ft cut. Two full coils would add 230 ft. Confirm the usable coil length and whether you can accept a partial coil.

List power feeds, joints and reference electrodes separately.

[Tank bottom ribbon and conductor bar](https://www.cathprocp.com/mmo-titanium-ribbon-anode.html?utm_source=github_readme&utm_medium=referral&utm_campaign=materials_rfq&utm_content=tank) · [Prepare a tank grid email](mailto:sales@cathprocp.com?subject=Tank%20grid%20%5BREPO-TANK%5D&body=Please%20quote%20these%20external%20tank%20bottom%20materials.%0D%0AMMO%20ribbon%20section%20and%20length%0D%0ABare%20Ti%20section%20and%20length%0D%0ACoils%2C%20continuous%20runs%20and%20accessories%0D%0ACountry%2C%20port%20and%20required%20date)

Review the draft and attach the drawing before sending. You can also send your own list to **sales@cathprocp.com** or [open WhatsApp](https://wa.me/8615978781890?text=Please%20review%20my%20material%20list.%20Ref%20REPO-LIST) at **+86 159 7878 1890**.
