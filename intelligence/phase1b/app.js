(function () {
  'use strict';
  const $ = (selector) => document.querySelector(selector);
  const data = JSON.parse($('#library').textContent),
    R = UWReview;
  const sectors = { hotels: 'Hotels & resorts', ...data.sectors };
  const levels = {
    small: 'Small business',
    middle: 'Middle market',
    large: 'Large account',
    unknown: 'Unclassified',
  };
  const fmtDate = (s) =>
    new Date(s).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      timeZone: 'UTC',
    });
  const esc = (s) =>
    String(s).replace(
      /[&<>"']/g,
      (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]
    );
  const icons = {
    new: 'M12 5v14M5 12h14',
    open: 'M3 18V5h7l2 3h9v3M3 19l3-8h16l-3 8z',
    save: 'M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4',
    placement: 'M4 20V5h5l2-2h9v17zM8 10h8M8 15h5',
    evidence: 'm4 6 2 2 4-5m2 3h8M4 13l2 2 4-5m2 3h8M4 20h16',
    handoff: 'M14 4H4v16h16v-6M12 12 21 3m-7 0h7v7',
    edit: 'm4 16 12-12 4 4-12 12H4zm10-10 4 4',
    pin: 'm9 3 11 11m-9-9-6 7 7 7 6-7M4 20l4-4',
    file: 'M6 3h8l5 5v13H6zM14 3v6h5m-10 4h7m-7 4h5',
    check: 'm4 12 5 5L20 6',
  };
  const svg = (name) =>
    `<svg viewBox="0 0 24 24" class="icon" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[name]}"/></svg>`;
  const button = (task, text, style = '', icon = '') =>
    `<button type="button" data-do="${task}" class="${style}">${icon ? svg(icon) : ''}${text}</button>`;
  const tag = (s, pill = true) =>
    `<span class="tag ${s.toLowerCase()}${pill ? ' pill' : ''}">${R.labels[s] || s}</span>`;
  const ref = (r) => `<span class="ref"><code>${r.id}</code>${data.lines[r.line]}</span>`;
  const options = (values, selected) =>
    values
      .map(
        ([key, label, disabled]) =>
          `<option value="${esc(key)}"${key === selected ? ' selected' : ''}${disabled ? ' disabled' : ''}>${esc(label)}</option>`
      )
      .join('');
  const field = (name, label, value = '', type = 'text', attributes = 'required') =>
    `<label class="field">${label}<input type="${type}" name="${name}" value="${esc(value)}" ${attributes}></label>`;
  const area = (name, label, value = '', attr = 'required') =>
    `<label class="field">${label}<textarea rows="2" maxlength="6000" name="${name}" ${attr}>${esc(value)}</textarea></label>`;
  const select = (name, label, values, selected) =>
    `<label class="field">${label}<select name="${name}">${options(values, selected)}</select></label>`;
  const form = $('#form'),
    modal = $('#modal');
  let file,
    plan,
    rows,
    selected,
    tab,
    dirty = false,
    toastTimer;
  const item = () => file.items.find((i) => i.id === selected);
  function notify(text) {
    clearTimeout(toastTimer);
    $('#toast').textContent = text;
    toastTimer = setTimeout(() => ($('#toast').textContent = ''), 3500);
  }
  function load(next, section = 'evidence', created = false) {
    const scope = R.validate(data, next);
    file = next;
    plan = scope;
    rows = new Map(plan.rows.map((r) => [r.id, r]));
    selected = file.priority || file.items[0]?.id;
    tab = section;
    dirty = created;
    render();
    window.scrollTo(0, 0);
  }
  function changed() {
    dirty = true;
    render();
  }
  function accountMeta(a) {
    return [
      sectors[a.sector],
      levels[plan.segment],
      a.revenue === null
        ? 'Revenue unknown'
        : '$' + a.revenue.toLocaleString('en-US', { maximumFractionDigits: 2 }) + ' revenue',
      a.locations === null
        ? 'Locations unknown'
        : `${a.locations} location${a.locations === 1 ? '' : 's'}`,
      ...(plan.portfolio ? ['Portfolio review'] : []),
      ...(a.largeCasualty ? ['Large casualty'] : []),
      'Effective ' + fmtDate(a.effective),
    ];
  }
  function render() {
    const q = R.queue(file),
      a = file.account,
      meta = accountMeta(a);
    $('#account').innerHTML =
      `<div class="eyebrow">Submission review ${file.sample ? '<span class="example">Fictional example</span>' : ''}</div>
      <h1>${esc(a.name)}</h1><div class="meta">${meta.map((t) => `<span>${esc(t)}</span>`).join('')}</div>`;
    $('#tabs').innerHTML = ['placement', 'evidence', 'handoff']
      .map(
        (key, i) =>
          `<button class="tab" data-do="${key}" aria-current="${tab === key}">${svg(key)}${['Placement', 'Evidence', 'Handoff'][i]}${i === 1 ? ` <span class="count" aria-label="${q.pending.length} unresolved">${q.pending.length}</span>` : ''}</button>`
      )
      .join('');
    const position = $('.queue')?.scrollTop || 0;
    $('#main').innerHTML =
      tab === 'placement' ? placement() : tab === 'handoff' ? handoff(q) : evidence(q);
    if ($('.queue')) {
      const rail = $('.queue'),
        active = $('.entry[aria-current=true]');
      rail.scrollTop = position;
      if (active) {
        const b = active.getBoundingClientRect(),
          box = rail.getBoundingClientRect();
        if (b.bottom > box.bottom) rail.scrollTop += b.bottom - box.bottom;
        if (b.top < box.top) rail.scrollTop += b.top - box.top;
      }
    }
    $('#storage').textContent =
      (dirty ? 'Unsaved changes · ' : '') + 'Offline pilot · Save file to keep a local copy.';
  }
  function placement() {
    return `<div class="content"><div class="panel block"><div class="heading"><h2>Why did this submission reach us?</h2>${button('brief', 'Edit placement', 'btn', 'edit')}</div>
      <p class="note">Requested lines · ${file.account.lines.map((l) => data.lines[l]).join(' · ')}</p>
      <div class="placement">${file.placement
        .map(
          (p, i) => `<section class="panel">
        ${tag(p.level)}<h3>${R.prompts[i][0]}</h3><p>${esc(p.note || R.prompts[i][1])}</p>${p.source ? `<p class="note">${svg('file')} ${esc(p.source)}</p>` : ''}
        </section>`
        )
        .join('')}</div>
        <p class="sub">Keep the reason for marketing separate from facts about the risk. Add a technical check when a record changes what you know about an exposure.</p>
        <div class="row" style="margin-top:16px">${button('evidence', 'Review evidence →', 'link')}</div></div></div>`;
  }
  function evidence(q) {
    return `<div class="grid"><section class="panel rail"><div class="top">
      <div class="heading"><h2>Review queue</h2>${button('library', 'Add check', '', 'new')}</div>
      <p class="sub">${q.pending.length} unresolved · ${q.items.length - q.pending.length} closed · ${plan.rows.length - q.items.length} outside queue</p></div>
      <div class="queue">${q.items
        .map((i) => {
          const r = rows.get(i.id);
          return `<button class="entry" aria-current="${selected === i.id}" data-do="select" data-id="${i.id}">
          <span class="row">${ref(r)}${file.priority === i.id && !i.closed ? `<span class="pin">${svg('pin')} First</span>` : ''}</span>
          <span class="title">${esc(r.title)}</span>${tag(i.status, false)}</button>`;
        })
        .join('')}</div></section>
      <section class="panel detail" id="detail">${selected ? detail(R.inspect(item()), rows.get(selected)) : '<div class="block">Add a check to begin the review.</div>'}</section></div>`;
  }
  function detail(i, r) {
    const v = i.review;
    const stale = v && v !== item().events.at(-1);
    const explain = !i.verified
      ? 'Check the entity, site, period and activity for each source.'
      : !i.canCompare
        ? 'Two distinct original records with matching scope are needed for a comparison.'
        : 'Compare the records and record your judgment. A missing detail alone does not establish a conflict.';
    const history = item()
      .events.map((e, index) => {
        const title =
          e.type === 'review'
            ? R.labels[e.result]
            : e.type === 'exclude'
              ? 'Source excluded'
              : (i.removed.has(index) ? 'Excluded · ' : '') + e.origin;
        return `<dt>${fmtDate(e.at)} · ${esc(title)}</dt><dd>${esc(e.type === 'source' ? e.text : e.note)} ${esc(e.type === 'review' ? e.next : '')}${e.type === 'review' && e.owner ? ' · ' + esc(e.owner) : ''}${e.type === 'source' ? ` · ${esc(e.cite)} · ${fmtDate(e.date)}` : ''}</dd>`;
      })
      .join('');
    return `<div class="block">
      <div class="heading">${ref(r)}${tag(i.status)}</div>
      <h2>${esc(r.title)}</h2>
      ${v ? `<p class="note">${stale ? '<b>Earlier assessment · </b>' : ''}${esc(v.note)}</p>` : `<p>${esc(r.question === r.title ? r.method : r.question)}</p>`}
      ${v?.next ? `<div class="inset"><div class="kicker">${stale ? 'Previous request' : 'Next question'} · ${esc(v.owner)}</div><p>${esc(v.next)}</p></div>` : ''}
      <div class="row tools">${button('review', 'Record review', 'btn', 'edit')}
        ${i.closed ? '' : button('priority', file.priority === r.id ? 'Remove priority' : 'Make first priority', 'link', 'pin')}</div>
    </div>
    <div class="block"><div class="heading"><h3>Evidence on file (${i.active.length})</h3>${button('source', 'Add record', '', 'new')}</div>
      ${file.sample && r.id === 'H014' && !item().events.some((e) => e.origin === 'Roof survey 58') ? `<div class="row"><button type="button" class="link" data-do="survey">Try a sample reply from engineering →</button></div>` : ''}
      ${i.active
        .map(
          (
            s
          ) => `<div class="record"><div class="heading"><h3>${esc(s.origin)}</h3><small>${fmtDate(s.date)}</small></div>
        <div class="sub break">${esc(s.cite)}</div><p>${esc(s.text)}</p>
        <div class="heading"><small class="${s.verified ? 'reconciled' : 'verify'}">${s.verified ? svg('check') + ' Scope checked' : 'Scope unconfirmed'}</small>
        ${button('replace-' + s.index, 'Correct or exclude', 'link')}</div></div>`
        )
        .join('')}
      ${!i.active.length ? '<p class="note">No records attached.</p>' : ''}
      ${!i.closed && i.status !== 'discrepancy' ? `<p class="sub">${explain}</p>` : ''}
    </div>
    <details class="block"><summary>What to check · ${levels[r.depth]} guidance</summary>
      <dl>${[
        [r.question === r.title ? 'Review method' : r.question, r.method],
        ['Start with', r.first],
        ['Verify against', r.other],
        ['Watch for', r.action],
      ]
        .map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`)
        .join('')}
      ${r.sources.map((s) => `<dt>${s.url ? `<a target="_blank" rel="noreferrer" href="${esc(s.url)}">${esc(s.title)} ↗</a>` : esc(s.title)}</dt><dd>${esc(s.limit)}</dd>`).join('')}</dl>
    </details>${history ? `<details class="block"><summary>Review history (${item().events.length})</summary><dl>${history}</dl></details>` : ''}`;
  }
  function briefContent(q) {
    const a = file.account;
    const groups = [
      ['Open work', q.pending],
      ['Closed checks', q.items.filter((i) => i.closed)],
    ];
    return `<div class="eyebrow">Admitted retail · ${file.sample ? 'Fictional example · ' : ''}Underwriting handoff</div>
      <h2>${esc(a.name)}</h2><p class="sub">${esc(accountMeta(a).join(' · '))}</p>
      <p class="sub">${a.lines.map((l) => data.lines[l]).join(' · ')} · Phase 1 ${data.version}</p>
      <div class="section"><h3>Underwriter’s next action</h3><p>${esc(file.handoff || 'No action recorded.')}</p>
        ${q.first ? `<p><b>${file.priority === q.first.id ? 'Priority' : 'First pending item'} · ${q.first.id}</b> ${esc(rows.get(q.first.id).title)}</p>` : ''}</div>
      <div class="section"><h3>Placement</h3>${file.placement.map((p, i) => `<p><b>${R.prompts[i][0]}</b> ${p.level}${p.note ? ' · ' + esc(p.note) : ''}${p.source ? `<br><span class="cite">${esc(p.source)}</span>` : ''}</p>`).join('')}</div>
      ${groups
        .map(
          ([label, items]) => `<div class="section"><h3>${label} (${items.length})</h3>
        <ul>${items
          .map((i) => {
            const r = rows.get(i.id),
              v = i.review,
              stale = v && v !== i.events.at(-1);
            return `<li><b>${r.id} · ${data.lines[r.line]} · ${esc(r.title)}</b> — ${R.labels[i.status]}
          ${v ? `<p>${stale ? 'Earlier assessment · ' : ''}${esc(v.note)}</p>` : ''}
          ${v?.next ? `<p>${stale ? 'Revisit request for ' : ''}<b>${esc(v.owner)}</b> · ${esc(v.next)}</p>` : ''}
          ${i.active.map((s) => `<p class="cite">${s.verified ? '' : '[Scope unconfirmed] '}${esc(s.origin)} · ${esc(s.cite)} · ${fmtDate(s.date)} — ${esc(s.text)}</p>`).join('')}</li>`;
          })
          .join('')}</ul></div>`
        )
        .join('')}
        <p class="sub">${q.items.length} checks in this queue. ${plan.rows.length - q.items.length} other library checks are outside this review. No authority to quote or bind is implied.</p>`;
  }
  function handoff(q) {
    return `<div class="content"><div class="heading no-print"><h2>Handoff</h2><div class="actions">${button('note', 'Edit next action', '', 'edit')}${button('print', 'Print / PDF')}${button('text', 'Download brief', 'btn', 'save')}</div></div>
       <section class="panel block letter" id="letter">${briefContent(q)}</section></div>`;
  }

  function dialog(title, body, submit, fn) {
    form.innerHTML = `<div class="heading"><h2 id="heading">${esc(title)}</h2><button type="button" class="link close" data-do="close" aria-label="Close">×</button></div><div class="body">${body}</div>
      <div class="dialog-actions actions"><span class="error" role="alert"></span>${button('close', submit ? 'Cancel' : 'Close')}${submit ? `<button type="submit" class="btn">${submit}</button>` : ''}</div>`;
    form.onsubmit = (e) => {
      e.preventDefault();
      if (!fn) return;
      try {
        const fd = new FormData(form);
        fn((key) => String(fd.get(key) ?? '').trim(), fd);
        modal.close();
      } catch (err) {
        $('.error').textContent = err.message;
      }
    };
    modal.showModal();
    modal.scrollTop = 0;
    form.querySelector('input,textarea,select')?.focus();
  }
  const replaceOK = () =>
    !dirty || window.confirm('Discard this review’s unsaved changes? Cancel to save a file first.');
  function newFile() {
    dialog(
      'New admitted retail review',
      `<p class="note">Use a fictional or de-identified file. Choose one operation for this review. Leave unconfirmed figures blank.</p>
      ${field('name', 'Account alias')}${select('sector', 'Operation', Object.entries(sectors), 'hotels')}
      ${field('effective', 'Effective date', '', 'date')}
      <div class="two">${field('revenue', 'Annual revenue (USD)', '', 'number', 'min="0" step=".01" placeholder="Unknown"')}${field('locations', 'Operating locations', '', 'number', 'min="0" step="1" placeholder="Unknown"')}</div>
      <fieldset><legend>Requested lines</legend>${Object.values(data.workbench_lines)
        .map(
          (l) =>
            `<label class="check"><input type="checkbox" name="lines" value="${l}">${data.lines[l]}</label>`
        )
        .join('')}</fieldset>
      <label class="check field"><input name="large" type="checkbox">Apply large casualty review to casualty lines</label>
      <p class="sub">The queue starts with the field guide’s priority checks. Add other checks as the facts warrant.</p>`,
      'Start review',
      (get, fd) => {
        const amount = (k) => (get(k) === '' ? null : Number(get(k)));
        const f = R.create(data, {
          name: get('name'),
          effective: get('effective'),
          sector: get('sector'),
          lines: fd.getAll('lines'),
          revenue: amount('revenue'),
          locations: amount('locations'),
          largeCasualty: !!get('large'),
        });
        if (replaceOK()) load(f, 'placement', true);
      }
    );
  }
  function editPlacement() {
    dialog(
      'Placement evidence',
      `<p class="note" style="margin-bottom:18px">Identify the original speaker, date and record location. Cite both sides of a conflict. Use Unknown if the evidence is missing.</p>` +
        file.placement
          .map(
            (p, i) => `<fieldset><legend>${R.prompts[i][0]}</legend>
        ${select(
          'state' + i,
          'Evidence status',
          R.confidence.map((s) => [s, s]),
          p.level
        )}
        ${area('note' + i, R.prompts[i][1], p.note, '')}${field('src' + i, 'Source and date', p.source, 'text', '')}</fieldset>`
          )
          .join(''),
      'Update placement',
      (get) => {
        const values = file.placement.map((p, i) => ({
          level: get('state' + i),
          note: get('note' + i),
          source: get('src' + i),
        }));
        R.validatePlacement(values);
        file.placement = values;
        changed();
      }
    );
  }
  function library() {
    const used = new Set(file.items.map((i) => i.id));
    const available = plan.rows.filter((r) => !used.has(r.id));
    dialog(
      'Add a check',
      `${field('keyword', 'Search this account’s library', '', 'search', 'placeholder="ID, topic or evidence"')}
      ${select('line', 'Line', [['', 'All requested lines'], ...['B', ...file.account.lines].map((l) => [l, data.lines[l]])], '')}
      <div id="results"></div>`
    );
    function list() {
      const q = form.elements.keyword.value.toLowerCase().trim(),
        line = form.elements.line.value;
      const results = available.filter(
        (r) =>
          (!line || r.line === line) &&
          [r.id, r.title, r.method, r.first, r.question, r.other].join(' ').toLowerCase().includes(q)
      );
      $('#results').innerHTML =
        results
          .map(
            (r) =>
              `<button type="button" data-do="add" data-id="${r.id}">${ref(r)}${esc(r.title)}</button>`
          )
          .join('') || '<p class="sub">No additional checks match this selection.</p>';
    }
    form.elements.keyword.oninput = form.elements.line.onchange = list;
    list();
  }
  function source(index, seed) {
    const target = item(),
      prev = target.events[index],
      current = seed || prev;
    dialog(
      prev ? 'Correct or exclude record' : 'Add evidence',
      `<p class="note">Cite the original document even when you received a forwarded copy. Reuse its identifier for every excerpt.</p>
      ${
        prev
          ? select(
              'mode',
              'Action',
              [
                ['replace', 'Correct the record'],
                ['exclude', 'Exclude from comparison'],
              ],
              'replace'
            ) + area('why', 'Reason for the change')
          : ''
      }
      <fieldset class="field" id="source-fields">${field('origin', 'Original record ID or title', current?.origin)}
      ${field('cite', 'Entity, location and page or section', current?.cite)}
      ${field('date', 'Record date', current?.date, 'date')}
      ${area('text', 'What does the record establish?', current?.text)}
      <label class="check"><input name="verified" type="checkbox">I checked the entity, site, period and activity.</label></fieldset>
      <p class="sub">Changes preserve earlier entries in the history and reopen completed comparisons.</p>`,
      prev ? 'Update evidence' : 'Add record',
      (get) => {
        const replay = { events: target.events.slice() };
        const at = new Date().toISOString();
        if (prev) R.append(replay, { type: 'exclude', index, at, note: get('why') });
        if (get('mode') !== 'exclude')
          R.append(replay, {
            type: 'source',
            at,
            origin: get('origin'),
            cite: get('cite'),
            date: get('date'),
            text: get('text'),
            verified: !!get('verified'),
          });
        target.events = replay.events;
        changed();
      }
    );
    if (prev)
      form.elements.mode.onchange = () => {
        const hidden = form.elements.mode.value === 'exclude';
        $('#source-fields').hidden = $('#source-fields').disabled = hidden;
      };
  }
  function review() {
    const target = item(),
      i = R.inspect(target),
      r = rows.get(selected),
      v = i.review;
    const prior = v === target.events.at(-1) ? v : null;
    const statuses = ['open', 'reconciled', 'discrepancy', 'na'].map((s) => [
      s,
      R.labels[s],
      s === 'na' ? !!i.active.length : s !== 'open' && !i.canCompare,
    ]);
    const lead = data.patterns[file.account.sector][r.line]?.owner || '';
    dialog(
      'Record review',
      `<b class="break">${esc(r.title)}</b>
      ${select('result', 'Review outcome', statuses, prior?.result || 'open')}
      <p class="sub">${!i.canCompare ? 'Reconciliation and discrepancies need two distinct original records with checked scope. ' : ''}${i.active.length ? 'Exclude irrelevant records before choosing Not applicable.' : ''}</p>
      ${area('note', 'Assessment and rationale', prior?.note)}
      <fieldset id="ask" class="field">${field('owner', 'Who should answer?', v?.owner || lead)}
      ${area('next', 'Next question', prior?.next || '')}</fieldset>`,
      'Save review',
      (get) => {
        const result = get('result');
        R.append(target, {
          type: 'review',
          at: new Date().toISOString(),
          result,
          note: get('note'),
          owner: get('owner'),
          next: get('next'),
        });
        if (R.inspect(target).closed && file.priority === selected) file.priority = '';
        changed();
      }
    );
    const adjust = () => {
      const hide = ['na', 'reconciled'].includes(form.elements.result.value);
      $('#ask').hidden = $('#ask').disabled = hide;
    };
    form.elements.result.onchange = () => {
      if (
        prior &&
        form.elements.result.value !== prior.result &&
        form.elements.note.value === prior.note
      ) {
        form.elements.note.value = '';
      }
      adjust();
    };
    adjust();
  }
  function help() {
    dialog(
      'Using the offline pilot',
      `<p>Use the fictional file or start a de-identified review. Scope is fixed when you start. Save a separate file for a different request.</p>
      <dl><dt>Placement</dt><dd>Identify the customer request, renewal alternative and timing. An agent’s statement can leave the underlying cause unknown.</dd>
      <dt>Evidence</dt><dd>Add records and record your own assessment. Two distinct identifiers permit a comparison. You must check independence and relevance. To verify an earlier record, use Correct or exclude. Set a priority to lead the handoff.</dd>
      <dt>Handoff</dt><dd>Download a readable summary or print it. The review covers only the queue. Other Phase 1 candidates remain available under Add check.</dd>
      <dt>Local files</dt><dd>Save file downloads a plain JSON copy including history. Use Open file to resume it. Nothing is uploaded or automatically stored. Protect the file and brief. External references open separately.</dd></dl>
      <p class="sub">Research pilot · No live Workbench connection, rating, binding or automated verification.</p>
      ${button('sample', 'Load the fictional hotel', 'link')}`
    );
  }
  function download(body, ext, mime) {
    const a = document.createElement('a');
    const url = URL.createObjectURL(new Blob([body], { type: mime }));
    a.href = url;
    a.download = (file.account.name.replace(/[^a-z0-9]+/gi, '-').slice(0, 64) || 'account') + '-' + ext;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }
  $('#load').onchange = async (e) => {
    const upload = e.target.files[0];
    e.target.value = '';
    if (!upload) return;
    try {
      if (upload.size > 10_000_000) throw new Error('The review file exceeds 10 MB.');
      const f = JSON.parse(await upload.text());
      if (replaceOK()) {
        load(f);
        notify('Review opened.');
      }
    } catch (err) {
      notify(
        err instanceof SyntaxError || err instanceof TypeError
          ? 'Invalid review file. Choose an exported JSON review.'
          : err.message
      );
    }
  };
  const actions = {
    new: newFile,
    open: () => $('#load').click(),
    help,
    library,
    brief: editPlacement,
    source: () => source(),
    review,
    close: () => modal.close(),
    print: () => window.print(),
    survey: () =>
      source(undefined, {
        origin: 'Roof survey 58',
        cite: 'Seaport Hotel · roof plan, p. 2',
        date: '2026-12-14',
        text: 'The west wing was replaced in September 2026. The east wing retains its 2012 membrane.',
        verified: false,
      }),
    note: () =>
      dialog(
        'Underwriter’s next action',
        area('note', 'Action, owner and rationale', file.handoff, ''),
        'Update handoff',
        (get) => {
          file.handoff = get('note');
          R.validate(data, file);
          changed();
        }
      ),
    priority: () => {
      file.priority = file.priority === selected ? '' : selected;
      changed();
    },
    sample: () => {
      if (replaceOK()) {
        modal.close();
        load(R.example(data));
      }
    },
    save: () => {
      R.validate(data, file);
      const json = JSON.stringify(file, null, 2);
      if (new Blob([json]).size > 10_000_000)
        throw new Error('The file exceeds this pilot’s 10 MB import limit.');
      download(json, 'review.json', 'application/json');
      dirty = false;
      $('#storage').textContent = 'Local download requested · Open file to resume.';
      notify('Review file prepared.');
    },
    text: () => download($('#letter').innerText, 'brief.txt', 'text/plain;charset=utf-8'),
  };
  document.addEventListener('click', (e) => {
    const b = e.target.closest('button[data-do]');
    if (!b) return;
    const { do: task, id } = b.dataset;
    try {
      if (['placement', 'evidence', 'handoff'].includes(task)) {
        tab = task;
        render();
        $('#tabs [aria-current=true]').focus({ preventScroll: true });
      } else if (task === 'select' || task === 'add') {
        if (task === 'add') {
          file.items.push({ id, events: [] });
          dirty = true;
          modal.close();
        }
        selected = id;
        render();
        $('.entry[aria-current=true]').focus({ preventScroll: true });
        if (window.matchMedia('(max-width:730px)').matches)
          $('#detail').scrollIntoView({ block: 'start' });
      } else if (task.startsWith('replace-')) source(Number(task.slice(8)));
      else actions[task]();
    } catch (err) {
      notify(err.message);
    }
  });
  window.addEventListener('beforeunload', (e) => {
    if (dirty) {
      e.preventDefault();
      e.returnValue = '';
    }
  });
  document
    .querySelectorAll('header button')
    .forEach((b) => b.insertAdjacentHTML('afterbegin', svg(b.dataset.do)));
  load(R.example(data));
})();
