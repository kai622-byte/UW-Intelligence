// All loss amounts in the wind example are millions of dollars.
const Desk = (() => {
  function closure(occupancy = 70, closed = 60) {
    const demand = 150 * occupancy / 100, open = 150 - closed;
    const lost = Math.max(0, demand - open) * 30;
    return { demand, open, lost, contribution: lost * (180 - 30) };
  }
  function frequency(a = 24, b = 12) {
    return [a / 600000 * 10000, b / 150000 * 10000];
  }
  function wind(rate = 5, cap = 25, hotels = 8) {
    const total = 6 * hotels, deductibles = Math.min(6, 30 * rate / 100) * hotels;
    const paid = Math.min(cap, total - deductibles);
    return { total, deductibles, paid, over: total - deductibles - paid, retained: total - paid };
  }
  function answers(id) {
    if (id === 0) return [closure().contribution];
    if (id === 1) return frequency();
    const w = wind();
    return [w.deductibles, w.paid, w.over];
  }
  function check(id, inputs) {
    return answers(id).map((value, i) => {
      const raw = String(inputs[i] ?? '').trim().replace(/^\$\s*/, '');
      return /^(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d*)?|\.\d+)$/.test(raw) &&
        Math.abs(Number(raw.replaceAll(',', '')) - value) < 1e-7;
    });
  }
  function fresh() {
    return { seen: [], calls: [], cite: {}, picks: {}, inputs: [], attempts: 0,
      solved: false, shown: false, stage: 0, page: [0, 0, 0], filed: false, best: null };
  }
  function pages(id, stage) {
    const list = stage === 1 ? ['scope', 'offer'] : ['guest', 'worker', 'auto', 'excess'];
    if ((id === 1 ? 2 : 1) === stage) list.unshift('calc');
    return [...list, 'cite' + stage];
  }
  function ready(file, key) {
    if (key === 'calc') return file.solved || file.shown;
    if (key.startsWith('cite')) return !!file.cite[key.slice(-1)];
    return key in file.picks;
  }
  function complete(id, file, stage) {
    return pages(id, stage).every(key => ready(file, key));
  }
  function records(c, f) {
    const list = [];
    c.spots.forEach((spot, i) => {
      if (!f.seen.includes(i)) return;
      const sources = [...spot.sources];
      if (f.calls.includes(i)) sources.push(spot.call.record);
      sources.forEach((rec, n) => list.push({ ...rec, code: i + '-' + n, i }));
    });
    return list;
  }
  function outcome(c, f, key) {
    const option = c.terms[key].options[f.picks[key]];
    const max = ['scope', 'offer'].includes(key) ? 9 : 8;
    const missing = option.needs !== undefined && !f.calls.includes(option.needs);
    const index = c.terms[key].spot;
    const unread = !f.seen.includes(index);
    const points = missing ? 0 : Math.round(option.credit * max * (unread ? 0.5 : 1));
    const gap = unread && points ? ' You left “' + c.spots[index].name + '” unread. Check that exhibit to substantiate the decision.' : '';
    return { ...option, max, points, feedback: missing ? option.unverified : option.feedback + gap };
  }
  function score(c, f) {
    const sources = records(c, f);
    const cited = [1, 2].map(s => sources.find(r => r.code === f.cite[s]));
    const evidence = f.seen.length * 2 + cited[0].p + cited[1].c;
    const calls = f.calls.slice(0, 2).reduce((total, i) => total + (c.spots[i].call.repeat ? 1 : 4), 0);
    const time = Math.max(0, calls - Math.max(0, f.calls.length - 2) * 4);
    const math = f.shown ? 8 : f.attempts > 1 ? 16 : 20;
    const property = ['scope', 'offer'].reduce((s, key) => s + outcome(c, f, key).points, 0);
    const casualty = ['guest', 'worker', 'auto', 'excess'].reduce((s, key) => s + outcome(c, f, key).points, 0);
    return { cited, evidence, time, math, property, casualty, total: evidence + time + math + property + casualty };
  }
  return { closure, wind, frequency, check, answers, fresh, pages, ready, complete, records, outcome, score };
})();
if (typeof module !== 'undefined') module.exports = Desk;
