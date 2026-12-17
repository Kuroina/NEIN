import assert from 'node:assert/strict';
import { iso, pathOf, slabOf, cylinder } from './upstream/iso-kit.mjs';

const projection = { origin: [300, 250], scale: 2, azimuth: 45, elevation: 30 };
assert.deepEqual(iso([0, 0, 0], projection), [300, 250]);
assert.ok(iso([0, 0, 10], projection)[1] < iso([0, 0, 0], projection)[1]);
assert.equal(pathOf([[0, 0], [2, 5]], true), 'M0 0L2 5Z');
for (const geometry of [
    slabOf({x: -5, y: -5, w: 20, d: 10, r: 2}, 0, 4, projection),
    cylinder(0, 0, 4, 4, 20, projection),
]) {
    assert.ok(geometry);
    const encoded = JSON.stringify(geometry);
    assert.ok(!encoded.includes('NaN') && /M[-0-9]/.test(encoded));
}
console.log('Anatomy origin, elevation, closed path, slab and cylinder passed.');
