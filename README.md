# Cathodic protection anode sizing

Estimate the active alloy mass for a marine structure or compare current output and capacity for a buried magnesium anode. Run the calculations locally with Node.js or use the [CathPro calculator](https://www.cathprocp.com/tools/cathodic-protection-anode-calculator.html). The calculations require no external packages.

## Buried anodes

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

## Marine anodes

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

## Related tools

- [Prepackaged magnesium anode dimensions](https://www.cathprocp.com/prepackaged-magnesium-anodes.html)
- [20GP shipping weight and pallet calculator](https://www.cathprocp.com/tools/anode-weight-container-calculator.html)
- [Technical resources](https://www.cathprocp.com/technical-resources.html)

CathPro · Jiaozuo Huayu Magnesium Co., Ltd. · [sales@cathprocp.com](mailto:sales@cathprocp.com) · [WhatsApp](https://wa.me/8615978781890)
