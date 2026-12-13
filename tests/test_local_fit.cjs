const assert = require('node:assert/strict');
const {estimate, list} = require('../tools/local_fit/fit.js');
assert.equal(list.length, 5);
assert.equal(estimate(2.5, 4096, 8).status, 'Puffer vorhanden');
assert.equal(estimate(6.6, 4096, 8).status, 'Knapp, testen');
assert.equal(estimate(14, 4096, 8).status, 'Eher zu wenig Speicher');
assert(estimate(6.6, 16384, 10).high > estimate(6.6, 2048, 10).high);
assert.equal(estimate(6.6, 0, 10), null);
