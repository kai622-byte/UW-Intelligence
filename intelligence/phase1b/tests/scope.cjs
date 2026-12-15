// node intelligence/phase1b/tests/scope.cjs
'use strict';
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const data = require('../../phase1/knowledge.json');
const { plan } = require('../scope.js');

const all = ['P', 'G', 'W', 'A', 'X'];
const hotel = { sector: 'hotels', lines: ['P', 'A'], revenue: 8_500_000, locations: 1 };
const scope = (overrides) => plan(data, { ...hotel, ...overrides });
const find = (result, id) => result.rows.find((row) => row.id === id);

for (const [revenue, expected] of [
  [null, 'unknown'],
  [0, 'small'],
  [9_999_999.99, 'small'],
  [10_000_000, 'middle'],
  [1_000_000_000, 'middle'],
  [1_000_000_000.01, 'large'],
]) {
  const result = scope({ revenue });
  assert.equal(result.segment, expected);
  assert.equal(find(result, 'H014').depth, expected);
}
assert.match(find(scope({ revenue: null }), 'H014').method, /Confirm the revenue/);
assert.equal(scope({ locations: null }).portfolio, null);
assert.equal(scope({ locations: 100 }).portfolio, false);
const portfolio = scope({ locations: 101 });
assert.equal(portfolio.segment, 'small');
assert.equal(portfolio.portfolio, true);
assert(portfolio.rows.every((row) => row.depth === 'large'));
assert.equal(find(portfolio, 'H014').method, data.hotel_reference.decisions[13].large.firstAction);
assert(find(portfolio, 'LC-P01').focus);

for (const sector of ['hotels', ...Object.keys(data.sectors)]) {
  const full = scope({ sector, lines: all });
  const isHotel = sector === 'hotels';
  assert.equal(full.rows.length, isHotel ? 135 : 137);
  assert.equal(full.rows.filter((row) => row.focus).length, isHotel ? 27 : 29);
  assert.equal(new Set(full.rows.map((row) => row.id)).size, full.rows.length);
  assert.equal(
    full.rows.some((row) => row.sector === 'common'),
    !isHotel
  );
  const large = scope({ sector, lines: all, revenue: 1_500_000_000 });
  assert.equal(large.rows.length, full.rows.length + 14);
  const casualty = scope({ sector, lines: all, largeCasualty: true });
  assert.equal(casualty.rows.length, full.rows.length + 11);
  for (const row of casualty.rows) {
    assert.equal(row.depth, ['B', 'P'].includes(row.line) ? 'small' : 'large');
  }
  for (const line of all) {
    const one = scope({ sector, lines: [line, line], locations: 101 });
    assert.deepEqual(new Set(one.rows.map((row) => row.line)), new Set(['B', line]));
    assert.equal(one.rows.length, large.rows.filter((row) => ['B', line].includes(row.line)).length);
  }
  for (const row of large.rows) {
    for (const key of ['id', 'title', 'question', 'method', 'first', 'other', 'action']) {
      assert(row[key]?.trim(), row.id + ' missing ' + key);
    }
    for (const source of row.sources) {
      assert(source.title && source.limit && !source.limit.includes('undefined'));
      assert(source.url === '' || source.url.startsWith('https://'));
    }
  }
}

const hotelRows = scope({ lines: all });
assert(!find(hotelRows, 'H125') && !find(hotelRows, 'H126'));
assert.match(find(hotelRows, 'H039').action, /specialist/);
assert.match(find(hotelRows, 'H096').action, /validated calculation/);
assert.match(find(hotelRows, 'H100').action, /authorized reviewer/);
assert(find(hotelRows, 'H014').focus && !find(hotelRows, 'H023').focus);
assert(find(scope({ sector: 'restaurants' }), 'RS-A01').focus);
for (const invalid of [
  { sector: 'constructor' },
  { lines: [] },
  { lines: ['P', 'B'] },
  { lines: ['ZZ'] },
  { revenue: NaN },
  { revenue: -1 },
  { revenue: '100' },
  { revenue: Infinity },
  { locations: -1 },
  { locations: 1.5 },
  { largeCasualty: 'false' },
])
  assert.throws(() => scope(invalid), TypeError);

const browser = {};
vm.runInNewContext(fs.readFileSync(require.resolve('../scope.js'), 'utf8'), browser);
assert.equal(JSON.stringify(browser.UWScope.plan(data, hotel)), JSON.stringify(scope({})));
console.log('Scope checks passed for all seven sectors and five coverage lines.');
