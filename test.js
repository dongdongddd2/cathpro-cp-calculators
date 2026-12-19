'use strict';
const assert = require('node:assert/strict');
const {capacity, soil} = require('./sizing.js');
const marine = {areaM2: 2800, meanMaM2: 22, years: 5, ahKg: 2000, utilization: 0.85, activeKg: 16};
const m = capacity(marine);
assert.equal(m.meanA, 61.6);
assert.ok(Math.abs(m.requiredKg - 1587.10588235294) < 1e-8);
assert.equal(m.byMass, 100);
const boundary = {...marine, areaM2: 50, meanMaM2: 17, years: 30, activeKg: 21.9};
assert.equal(capacity(boundary).byMass, 6);
assert.equal(capacity({...boundary, areaM2: 50.0000001}).byMass, 7);
assert.equal(capacity({...marine, activeKg: 8}).byMass, 199);
assert.equal(capacity({...marine, areaM2: 100, meanMaM2: 10, years: 1, ahKg: 876, utilization: 1, activeKg: 5}).byMass, 2);
const sample = {areaM2: 1200, exposedPct: 3, bareMaM2: 15, years: 20,
  rhoOhmCm: 3500, lengthMm: 864, diameterMm: 191, drivingV: 0.90,
  ahKg: 1100, utilization: 0.85, activeKg: 7.7};
const r = soil(sample);
assert.equal(r.meanA, 0.54);
assert.ok(Math.abs(r.resistanceOhm - 16.7) < 0.1);
assert.equal(r.byCurrent, 11);
assert.equal(r.byMass, 14);
assert.equal(r.count, 14);
assert.ok(r.capacityYears >= sample.years);
const dry = soil({...sample, rhoOhmCm: 7000});
assert.equal(dry.outputA, r.outputA / 2);
assert.equal(dry.count, dry.byCurrent);
for (const x of [0, -1, NaN, Infinity, '', '1']) {
  for (const key of Object.keys(sample)) assert.throws(() => soil({...sample, [key]: x}), RangeError);
  for (const key of Object.keys(marine)) assert.throws(() => capacity({...marine, [key]: x}), RangeError);
}
for (const item of [{exposedPct: 101}, {diameterMm: 864}, {utilization: 1.1}]) {
  assert.throws(() => soil({...sample, ...item}), RangeError);
}
console.log('All checks passed.');
