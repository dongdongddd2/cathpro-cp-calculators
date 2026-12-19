// CathPro | Preliminary estimates in SI units, except where named explicitly.
'use strict';

function positive(...values) {
  if (!values.every(v => Number.isFinite(v) && v > 0)) {
    throw new RangeError('Use positive finite numbers.');
  }
}

function units(value) {
  const nearest = Math.round(value);
  // An exact integer ratio can drift by a few floating-point units.
  const tolerance = Math.min(1e-9, 4 * Number.EPSILON * value);
  const n = nearest > 0 && Math.abs(value - nearest) <= tolerance
    ? nearest : Math.ceil(value);
  if (!(n >= 1 && Number.isSafeInteger(n))) throw new RangeError('Check the units.');
  return n;
}

// Mean current method. Exclude the core, cable, packaging and backfill from activeKg.
function capacity({areaM2, meanMaM2, years, ahKg, utilization, activeKg}) {
  positive(areaM2, meanMaM2, years, ahKg, utilization, activeKg);
  if (utilization > 1) throw new RangeError('Utilization must be at most 1.');
  const meanA = areaM2 * meanMaM2 / 1000;
  const requiredKg = meanA * 8760 * years / (ahKg * utilization);
  positive(meanA, requiredKg);
  return {meanA, requiredKg, byMass: units(requiredKg / activeKg)};
}

// Dwight approximation for a single slender vertical package in uniform soil.
// The caller supplies the effective driving voltage under load.
function soil({rhoOhmCm, lengthMm, diameterMm, drivingV, exposedPct, bareMaM2, ...params}) {
  positive(rhoOhmCm, lengthMm, diameterMm, drivingV, exposedPct, bareMaM2);
  if (exposedPct > 100 || lengthMm <= diameterMm) {
    throw new RangeError('Check the exposed fraction and package geometry.');
  }
  const c = capacity({...params, meanMaM2: bareMaM2 * exposedPct / 100});
  const resistanceOhm = rhoOhmCm / 100 / (2 * Math.PI * lengthMm / 1000)
    * (Math.log(8 * lengthMm / diameterMm) - 1);
  const outputA = drivingV / resistanceOhm;
  positive(resistanceOhm, outputA);
  const byCurrent = units(c.meanA / outputA);
  const count = Math.max(c.byMass, byCurrent);
  const capacityYears = count * params.activeKg * params.ahKg * params.utilization / (c.meanA * 8760);
  positive(capacityYears);
  return {...c, resistanceOhm, outputA, byCurrent, count, capacityYears};
}

if (typeof module !== 'undefined') module.exports = {capacity, soil};
