// Run with node game/tests/logic.cjs. No dependencies required.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const Desk = require('../engine.js');
const cases = require('../cases.js');
const bank = require('../../curriculum/underwriting.json');
const guide = vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../guide.js'),'utf8')+'\nGUIDE');
assert.deepEqual(Desk.closure(), { demand:105, open:90, lost:450, contribution:67500 });
assert.equal(Desk.closure(60).lost, 0);
assert.equal(Desk.closure(90).contribution, 202500);
assert.equal(Desk.closure(100,150).lost, 4500);
assert.deepEqual(Desk.frequency(),[0.4,0.8]);
assert.deepEqual(Desk.frequency(24,6),[0.4,0.4]);
assert.deepEqual(Desk.wind(),{total:48, deductibles:12, paid:25, over:11, retained:23});
assert.equal(Desk.wind(2).paid,25);
assert.equal(Desk.wind(5,50).paid,36);
for (let d=1;d<=10;d++) for(let cap=5;cap<=60;cap++) {
  const w=Desk.wind(d,cap);
  assert(w.over>=0 && w.paid<=cap && w.deductibles>=0);
  assert(Math.abs(w.retained-w.over-w.deductibles)<1e-8);
}
assert.deepEqual(Desk.check(0,['$67,500.00']),[true]);
assert.deepEqual(Desk.check(1,['.40','0.8']),[true,true]);
assert.deepEqual(Desk.check(2,['12','25','11']),[true,true,true]);
for(const raw of ['','6,7500','67500x','67500e0','-67500','<b>67500</b>']) assert.equal(Desk.check(0,[raw])[0],false);
let paths=0;
cases.forEach((c,id)=>{
  const keys=Object.keys(c.terms);
  assert.equal(c.spots.length,5);
  assert.equal(keys.length,6);
  for(const d of bank.decisions) {
    const copy=guide[c.tier][Number(d.id.slice(1))];
    assert.equal(copy.id,d.id);
    assert.equal(copy.row,d.workbookRow);
    assert.equal(copy.title,d.decision);
    for (const [k,v] of Object.entries(d[c.tier])) assert.equal(copy[k],v);
  }
  for(const topic of [...c.spots,...Object.values(c.terms)]) {
    for (const ref of topic.refs) assert(guide[c.tier][ref]);
  }
  let winningPairs = 0;
  for(let i=0;i<4;i++)for(let j=i+1;j<5;j++){
    const f=Desk.fresh();
    assert(!Desk.complete(id,f,1));
    f.calls=[i,j];
    f.seen=[0,1,2,3,4];
    f.solved=true; f.attempts=1;
    const records=Desk.records(c,f);
    f.cite={1:records.find(r=>r.p===6).code,2:records.find(r=>r.c===6).code};
    let winners=0;
    for(let branch=0;branch<3**keys.length;branch++){
      keys.forEach((k,m)=>f.picks[k]=Math.floor(branch/3**m)%3);
      assert(Desk.complete(id,f,1)&&Desk.complete(id,f,2));
      const score=Desk.score(c,f);
      assert(score.total>=0&&score.total<=100);
      if (score.total===100) winners++;
      for(const k of keys) assert(Desk.outcome(c,f,k).feedback.length>12);
      paths++;
    }
    if(winners>1) winningPairs++;
    f.calls=[0,1,2,3,4];
    assert.equal(Desk.score(c,f).time,0);
    f.attempts=2;
    assert.equal(Desk.score(c,f).math,16);
    f.shown=true;
    assert.equal(Desk.score(c,f).math,8);
  }
  assert(winningPairs>=2,c.name+' needs more viable call pairs');
});
console.log('Passed calculations, curriculum parity and '+paths.toLocaleString('en-US')+' decision paths.');
