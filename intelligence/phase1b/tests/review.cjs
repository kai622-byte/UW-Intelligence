const assert = require('node:assert/strict');
const R = require('../review.js');
const d = require('../../phase1/knowledge.json');
const file = R.example(d);
R.validate(d, file);
assert.deepEqual(
  R.queue(file).items.map((i) => i.status),
  ['open', 'discrepancy', 'verify', 'unreviewed', 'reconciled']
);
const roof = file.items[0],
  [invoice] = roof.events;
const closing = file.items[4].events.at(-1);
const add = (event) => R.append(roof, event);
const status = (expected) => assert.equal(R.inspect(roof).status, expected);
assert.throws(() => add(closing), /two distinct/);
add({ ...invoice, origin: '  ROOFING    INVOICE 481 ', cite: 'p. 3' });
status('open');
assert.throws(() => add(closing), /two distinct/);
add({ ...invoice, origin: 'Survey', verified: false });
status('verify');
assert.throws(() => add(closing), /two distinct/);
const exclude = (index) => add({ type: 'exclude', at: invoice.at, index, note: 'Wrong record' });
exclude(3);
assert.throws(() => exclude(3));
status('open');
add({ ...invoice, origin: 'Survey' });
status('compare');
assert.throws(() => add({ ...closing, result: 'na' }));
add({ ...closing, note: 'Survey supports the invoice.' });
status('reconciled');
assert.equal(R.queue(file).first.id, 'H084');
exclude(5);
status('recheck');
assert.equal(R.queue(file).first.id, 'H014');
assert.throws(() => add(closing), /two distinct/);
assert.throws(() => add({ ...invoice, date: '2026-02-31' }));
const unreviewed = file.items[3];
assert.throws(() => R.append(unreviewed, { ...closing, result: 'open' }), /required/);
assert.throws(() => R.append(unreviewed, { ...closing, result: 'na', note: ' ' }), /required/);
R.append(unreviewed, { ...closing, result: 'na', note: 'Does not apply to the request.' });
assert.equal(R.inspect(unreviewed).status, 'na');
R.append(unreviewed, invoice);
assert.equal(R.inspect(unreviewed).status, 'recheck');
const roundtrip = JSON.parse(JSON.stringify(file));
R.validate(d, roundtrip);
assert.deepEqual(R.queue(roundtrip), R.queue(file));
roundtrip.placement[1] = {
  level: 'Supported',
  note: 'Territorial withdrawal',
  source: 'Carrier notice, dated 12/07/26',
};
assert.deepEqual(R.queue(roundtrip), R.queue(file));
for (const mutate of [
  (f) => (f.catalog = 'other'),
  (f) => (f.format = 'other'),
  (f) => (f.account.sector = ['hotels']),
  (f) => f.items.pop(),
  (f) => f.items.push(f.items[0]),
  (f) => (f.priority = 'H000'),
  (f) => f.items.push({ id: 'H128', events: [] }),
  (f) => (f.placement[0].source = ''),
  (f) => (f.items[1].events[0].verified = false),
  (f) => (f.items[1].events[0].origin = f.items[1].events[1].origin),
  (f) => (f.items[1].events[2].type = 'bogus'),
  (f) => (f.items[2].events[0].cite = ''),
  (f) => (f.items[3].events[0].result = 'reconciled'),
  (f) => (f.items[0].events[4].index = 12),
]) {
  const copy = structuredClone(file);
  mutate(copy);
  assert.throws(() => R.validate(d, copy), String(mutate));
}
for (const sector of ['hotels', ...Object.keys(d.sectors)]) {
  for (const l of Object.values(d.workbench_lines)) {
    const f = R.create(d, { ...file.account, sector, lines: [l], locations: null, revenue: null });
    const plan = R.validate(d, f);
    assert.equal(f.items.length, plan.rows.filter((i) => i.focus).length);
    assert.equal(R.queue(f).pending.length, f.items.length);
    assert(f.items.every((i) => R.inspect(i).status === 'unreviewed'));
    f.items.pop();
    assert.throws(() => R.validate(d, f), /starting checks/);
  }
}
console.log('Review, evidence history, placement isolation, scope and import checks passed.');
