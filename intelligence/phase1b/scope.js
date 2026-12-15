// Project Phase 1 evidence guidance onto a single admitted retail submission.
// The result describes work to consider, never evidence already obtained.
(() => {
  'use strict';

  // Phase 1 marks the hotel starting set in guide.template.html rather than in JSON.
  const hotelFocus = new Set([
    1, 2, 3, 9, 10, 14, 18, 22, 25, 31, 35, 36, 40, 45, 46, 49, 52, 54, 56, 64, 74, 84, 85, 95, 99, 108,
    128,
  ]);
  const guidance = {
    specialist: 'Route this question to the relevant specialist.',
    human: 'Record the authorized reviewer and the basis for the decision.',
    calculation: 'Use a validated calculation with documented assumptions and review.',
  };
  const unknownMethod =
    'Confirm the revenue period and operating entities. Address the material exposure without assigning a size band.';

  function sources(directory, keys) {
    return keys.map((key) => {
      const entry = directory[key];
      return {
        title: entry.title,
        url: entry.url?.startsWith('https://') ? entry.url : '',
        limit: entry.limit || [entry.use, entry.limitations].filter(Boolean).join(' '),
      };
    });
  }

  function hotelRow(hotel, record, depth) {
    const tier = record[depth] || record.small;
    return {
      id: record.id,
      line: record.line,
      sector: 'hotels',
      title: record.decision,
      focus: hotelFocus.has(Number(record.id.slice(1))),
      depth,
      method: depth === 'unknown' ? unknownMethod : tier.firstAction,
      first: tier.evidence,
      other: tier.verification,
      question: record.decision,
      action: [tier.uncertainty, guidance[record.boundary]].filter(Boolean).join(' '),
      sources: sources(hotel.sources, tier.refs),
    };
  }

  function plan(data, { sector, lines, revenue = null, locations = null, largeCasualty = false }) {
    if (sector !== 'hotels' && !Object.keys(data.sectors).includes(sector)) {
      throw new TypeError('Choose one recognized operation.');
    }
    const validLines = Object.values(data.workbench_lines);
    if (!Array.isArray(lines) || !lines.length || lines.some((line) => !validLines.includes(line))) {
      throw new TypeError('Choose at least one supported coverage line.');
    }
    if (revenue !== null && (!Number.isFinite(revenue) || revenue < 0)) {
      throw new TypeError('Use nonnegative annual revenue in USD or leave it unknown.');
    }
    if (locations !== null && (!Number.isSafeInteger(locations) || locations < 0)) {
      throw new TypeError('Use a nonnegative whole location count or leave it unknown.');
    }
    if (typeof largeCasualty !== 'boolean')
      throw new TypeError('Select or clear large casualty review.');

    const rules = data.segment_rules;
    const segment =
      revenue === null
        ? 'unknown'
        : revenue < rules.small_below_usd
          ? 'small'
          : revenue <= rules.middle_through_usd
            ? 'middle'
            : 'large';
    const portfolio = locations === null ? null : locations > rules.portfolio_more_than_locations;
    const requested = new Set(['B', ...lines]);
    const depthFor = (line) =>
      portfolio || (largeCasualty && rules.large_casualty_lines.includes(line)) ? 'large' : segment;

    const rows = [];
    if (sector === 'hotels') {
      // Hotel account checks already include the shared foundation. Keep technical
      // pricing with the pricing process, outside the evidence review queue.
      for (const record of data.hotel_reference.decisions) {
        if (requested.has(record.line) && record.boundary !== 'out-of-scope') {
          rows.push(hotelRow(data.hotel_reference, record, depthFor(record.line)));
        }
      }
    }
    const groups = sector === 'hotels' ? ['complex'] : [sector, 'complex', 'common'];
    for (const group of groups) {
      for (const r of data.criteria) {
        if (r.sector !== group || !requested.has(r.line)) continue;
        const depth = depthFor(r.line);
        if (group === 'complex' && depth !== 'large') continue;
        rows.push({
          id: r.id,
          line: r.line,
          sector: r.sector,
          title: r.title,
          focus: r.scope !== 'If exposed',
          depth,
          method: depth === 'unknown' ? unknownMethod : r[depth],
          first: r.first,
          other: r.other,
          question: r.question,
          action: r.action,
          sources: sources(data.sources, r.sources),
        });
      }
    }
    return { segment, portfolio, rows };
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = { plan };
  else globalThis.UWScope = { plan };
})();
