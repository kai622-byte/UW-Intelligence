/* A local human review. State is derived from an ordered record of evidence and decisions. */
(function (root, factory) {
  if (typeof module === 'object') module.exports = factory(require('./scope.js'));
  else root.UWReview = factory(root.UWScope);
})(globalThis, function (scope) {
  'use strict';
  const format = 'uw-intelligence/admitted-retail/1';
  const prompts = [
    ['Why now?', 'What prompted the search?'],
    ['What is still available?', 'What exactly did the incumbent offer or withdraw?'],
    ['Why us?', 'Which lines, terms or participation does the client need from us?'],
    ['Who decides, and when?', 'Identify the decision maker and the actual deadline.'],
  ];
  const confidence = ['Unknown', 'Reported', 'Supported', 'Conflicting'];
  const labels = {
    unreviewed: 'Unreviewed',
    open: 'Open question',
    verify: 'Check source',
    compare: 'Compare records',
    discrepancy: 'Discrepancy for review',
    recheck: 'Recheck',
    reconciled: 'Reconciled',
    na: 'Not applicable',
  };
  const resolved = (status) => status === 'na' || status === 'reconciled';
  function check(ok, why) {
    if (!ok) throw new Error(why);
  }
  function string(s, required = true) {
    check(
      typeof s === 'string' && (!required || s.trim()) && s.length <= 6000,
      'Provide the required text, up to 6,000 characters per field.'
    );
  }
  function date(value) {
    check(
      typeof value === 'string' &&
        /^\d{4}-\d{2}-\d{2}$/.test(value) &&
        Number.isFinite(Date.parse(value)) &&
        new Date(value).toISOString().slice(0, 10) === value,
      'Use a valid date.'
    );
  }
  function candidates(data, account) {
    string(account.name);
    string(account.sector);
    date(account.effective);
    check(
      Object.hasOwn(data.sectors, account.sector) || account.sector === 'hotels',
      'Select a specialty.'
    );
    check(
      Array.isArray(account.lines) &&
        account.lines.length &&
        new Set(account.lines).size === account.lines.length &&
        account.lines.every((l) => Object.values(data.workbench_lines).includes(l)),
      'Select at least one requested line.'
    );
    check(
      account.locations === null || (Number.isSafeInteger(account.locations) && account.locations >= 0),
      'Check the location count.'
    );
    check(
      account.revenue === null ||
        (Number.isFinite(account.revenue) &&
          account.revenue >= 0 &&
          account.revenue <= Number.MAX_SAFE_INTEGER),
      'Check annual revenue.'
    );
    check(typeof account.largeCasualty === 'boolean', 'Confirm the large casualty selection.');
    return scope.plan(data, account);
  }
  function create(data, account, sample = false) {
    const plan = candidates(data, account);
    return {
      format,
      catalog: data.version,
      sample,
      account,
      placement: prompts.map(() => ({ level: 'Unknown', note: '', source: '' })),
      items: sample ? [] : plan.rows.filter((r) => r.focus).map((r) => ({ id: r.id, events: [] })),
      priority: '',
      handoff: '',
    };
  }
  function facts(events) {
    const state = replayState(events);
    events.forEach(state.update);
    const removed = new Set(events.filter((e) => e.type === 'exclude').map((e) => e.index));
    const active = events
      .map((e, i) => ({ ...e, index: i }))
      .filter((e) => e.type === 'source' && !removed.has(e.index));
    return { active, removed, verified: active.every((e) => e.verified), canCompare: state.canCompare };
  }
  function inspect(item) {
    const details = facts(item.events);
    const { active, verified, canCompare } = details;
    const last = item.events.at(-1);
    const review = item.events.findLast((e) => e.type === 'review');
    let status = 'unreviewed';
    if (!verified) status = 'verify';
    else if (last && last === review) status = review.result;
    else if (review && review.result !== 'open') status = 'recheck';
    else if (canCompare) status = 'compare';
    else if (active.length || review || last) status = 'open';
    return { ...details, review, status, closed: resolved(status) };
  }
  function replayState(events = []) {
    const active = new Set(),
      origins = new Map();
    let unchecked = 0;
    function update(e, index) {
      if (e.type === 'review') return;
      const adding = e.type === 'source';
      const source = adding ? e : events[e.index];
      if (adding) active.add(index);
      else active.delete(e.index);
      const origin = source.origin.trim().toLowerCase().replace(/\s+/g, ' ');
      const count = (origins.get(origin) || 0) + (adding ? 1 : -1);
      if (count) origins.set(origin, count);
      else origins.delete(origin);
      if (!source.verified) unchecked += adding ? 1 : -1;
    }
    return {
      active,
      update,
      get canCompare() {
        return !unchecked && origins.size >= 2;
      },
    };
  }
  function validateEvent(event, state) {
    const { active, canCompare } = state;
    const e = event;
    check(typeof e.at === 'string' && Number.isFinite(Date.parse(e.at)), 'Missing entry time.');
    if (e.type === 'source') {
      string(e.origin);
      string(e.cite);
      date(e.date);
      string(e.text);
      check(typeof e.verified === 'boolean', 'Confirm the source status.');
    } else if (e.type === 'exclude') {
      check(active.has(e.index), 'Select an active record.');
      string(e.note);
    } else {
      check(
        e.type === 'review' && ['reconciled', 'discrepancy', 'na', 'open'].includes(e.result),
        'Unknown review outcome.'
      );
      if (['reconciled', 'discrepancy'].includes(e.result))
        check(canCompare, 'Check the scope of two distinct original records first.');
      if (e.result === 'na')
        check(!active.size, 'Resolve or exclude active evidence before marking this item inapplicable.');
      string(e.note);
      string(e.owner, !resolved(e.result));
      string(e.next, !resolved(e.result));
      check(
        !resolved(e.result) || (!e.next && !e.owner),
        'Closed items cannot carry a pending request.'
      );
    }
  }
  function append(item, event) {
    const state = replayState(item.events);
    item.events.forEach(state.update);
    validateEvent(event, state);
    item.events.push(event);
  }
  function validatePlacement(placement) {
    check(
      Array.isArray(placement) && placement.length === prompts.length,
      'Incomplete placement brief.'
    );
    for (const p of placement) {
      check(confidence.includes(p.level), 'Unknown placement evidence status.');
      string(p.source, p.level !== 'Unknown');
      string(p.note, p.level !== 'Unknown');
    }
  }
  // Rebuild the catalog scope and replay the history on import. Never accept a saved status as proof.
  function validate(data, file) {
    check(
      file?.format === format && file.catalog === data.version && typeof file.sample === 'boolean',
      'Choose a review file saved by this edition.'
    );
    const plan = candidates(data, file.account);
    validatePlacement(file.placement);
    const allowed = new Set(plan.rows.map((r) => r.id));
    check(Array.isArray(file.items) && file.items.length <= allowed.size, 'Invalid review queue.');
    for (const item of file.items) {
      check(allowed.delete(item.id) && Array.isArray(item.events), 'Duplicate or out-of-scope check.');
      const state = replayState(item.events);
      item.events.forEach((e, i) => {
        validateEvent(e, state);
        state.update(e, i);
      });
    }
    const required = file.sample
      ? ['H014', 'H084', 'H046', 'H023', 'H001']
      : plan.rows.filter((r) => r.focus).map((r) => r.id);
    check(
      required.every((id) => file.items.some((i) => i.id === id)),
      'This file is missing starting checks.'
    );
    string(file.handoff, false);
    check(file.priority === '' || file.items.some((i) => i.id === file.priority), 'Invalid priority.');
    return plan;
  }
  function queue(file) {
    const items = file.items.map((i) => ({ ...i, ...inspect(i) }));
    const pending = items.filter((i) => !i.closed);
    const first =
      pending.find((i) => i.id === file.priority) || pending.find((i) => i.review?.next) || pending[0];
    return { items, pending, first };
  }
  function example(data) {
    const file = create(
      data,
      {
        name: 'Alder Quay Hotels',
        sector: 'hotels',
        revenue: 28000000,
        locations: 3,
        lines: ['P', 'W', 'A'],
        largeCasualty: false,
        effective: '2027-01-01',
      },
      true
    );
    file.placement = [
      {
        level: 'Reported',
        note: 'The retail agent says the incumbent is leaving the account. The reason is unconfirmed.',
        source: 'M. Ellis, submission email · Dec 7, 2026',
      },
      { level: 'Unknown', note: 'No renewal terms or nonrenewal notice in the file.', source: '' },
      {
        level: 'Supported',
        note: 'The client requested replacement property, workers’ compensation and auto terms for three hotels. Match the $25,000 water deductible.',
        source: 'Signed client instructions · Dec 8, 2026 · p. 1',
      },
      {
        level: 'Reported',
        note: 'The controller expects to select a carrier by December 22.',
        source: 'M. Ellis, call note · Dec 9, 2026',
      },
    ];
    const source = (origin, cite, date, text, verified = true) => ({
      type: 'source',
      origin,
      cite,
      date,
      text,
      verified,
    });
    const review = (result, note, owner = '', next = '') => ({
      type: 'review',
      result,
      note,
      owner,
      next,
    });
    let minute = 0;
    function add(id, ...events) {
      const item = { id, events: [] };
      for (const e of events)
        append(item, { ...e, at: new Date(Date.UTC(2026, 11, 10, 15, minute++)).toISOString() });
      file.items.push(item);
    }
    add(
      'H014',
      source(
        'Roofing invoice 481',
        'Seaport Hotel · p. 2',
        '2026-09-14',
        'Replacement membrane and flashing for the west wing only.'
      ),
      review(
        'open',
        'The invoice establishes work on the west wing. The east wing’s roof age remains unknown.',
        'Chief engineer',
        'Can you provide the east wing roof survey or a dated closeout showing which sections were replaced?'
      )
    );
    add(
      'H084',
      source(
        'Signed auto supplement',
        'Seaport Hotel · §4',
        '2026-12-02',
        'All airport transfers in November were driven by the shuttle vendor.'
      ),
      source(
        'November dispatch log',
        'Seaport Hotel · trip 181',
        '2026-11-18',
        'Hotel employee drove an overflow airport transfer on November 18.'
      ),
      review(
        'discrepancy',
        'The operator accounts differ for one November trip. Vehicle ownership and the extent of staff driving are unresolved.',
        'Transport dispatcher',
        'Who drove trip 181, whose vehicle was used and which other trips did hotel staff cover?'
      )
    );
    add(
      'H046',
      source(
        'Payroll register',
        'Q3 · housekeeping',
        '2026-09-30',
        'Alder Staffing appears on a payroll extract. The location is missing.',
        false
      ),
      review(
        'open',
        'Match the payroll extract to the correct hotel before using it.',
        'Payroll manager',
        'Which property and employing entity does the Q3 housekeeping register cover?'
      )
    );
    add('H023');
    add(
      'H001',
      source(
        '2025 operating statement',
        'Consolidated · p. 3',
        '2026-03-11',
        'Three operated hotels reported $28 million in 2025 revenue.'
      ),
      source(
        '2025 property ledgers',
        'Year-end rollup · all sites',
        '2026-01-31',
        'Seaport $12M, Foundry $9M and Park $7M. No other operations.'
      ),
      review('reconciled', 'The site ledgers reconcile to $28 million for the same entities and year.')
    );
    file.priority = 'H014';
    file.handoff =
      'Ask the retail agent for the incumbent’s written position. Review the roof and passenger use evidence independently of the reason for marketing.';
    return file;
  }
  return {
    prompts,
    confidence,
    labels,
    candidates,
    create,
    append,
    inspect,
    validatePlacement,
    validate,
    queue,
    example,
  };
});
