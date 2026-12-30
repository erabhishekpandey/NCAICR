'use strict';
// Used only by the GitHub Pages copy of the site, which has no server. It does in
// the browser what core/agri.py and core/tool_views.py do in Python, so change both.
const DATA = JSON.parse(document.querySelector('#tool-data')?.textContent ?? '{}');
const MONTHS = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const nepal = new Date(Date.now() + 5.75 * 3600e3);
const thisMonth = nepal.getUTCMonth();
const $ = selector => document.querySelector(selector);
const esc = text => String(text ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt()};`);
const fixed = (value, digits = 0) => value.toLocaleString('en-US', { minimumFractionDigits: digits, maximumFractionDigits: digits, useGrouping: false });
const grouped = value => Math.round(value).toLocaleString('en-US');
const short = value => fixed(value, Math.abs(value - Math.round(value)) < 1e-9 ? 0 : 1);
const place = key => DATA.places.find(p => p.key === key) ?? DATA.places.find(p => p.key === 'itahari');
const sum = list => list.reduce((a, b) => a + b, 0);
const query = new URLSearchParams(location.search);

function bars(rows, label, highlight = -1, height = 240) {
  const [width, left, right, top, bottom] = [720, 44, 8, 16, 28];
  const peak = Math.max(1, ...rows.map(r => r[1]));
  const power = 10 ** Math.floor(Math.log10(peak / 4));
  const step = [1, 2, 2.5, 5, 10].find(m => m * power >= peak / 4) * power;
  const ceiling = step * Math.ceil(peak / step);
  const plotH = height - top - bottom;
  const slot = (width - left - right) / rows.length;
  const barW = Math.min(slot - 4, 40);
  const base = top + plotH;
  const grid = Array.from({ length: Math.round(ceiling / step) + 1 }, (_, n) => {
    const y = (top + plotH * (1 - step * n / ceiling)).toFixed(1);
    return `<line class="grid" x1="${left}" x2="${width - right}" y1="${y}" y2="${y}"/><text x="${left - 8}" y="${y}" dy="4" text-anchor="end">${+(step * n).toPrecision(6)}</text>`;
  }).join('');
  const marks = rows.map(([name, value, tip], i) => {
    const x = left + slot * i + (slot - barW) / 2;
    const h = plotH * value / ceiling;
    const r = Math.min(4, h);
    const path = h > 0.3 ? `<path class="bar" d="M${x} ${base}V${base - h + r}q0 ${-r} ${r} ${-r}h${barW - 2 * r}q${r} 0 ${r} ${r}V${base}Z"/>` : '';
    return `<g tabindex="0" role="img" aria-label="${esc(tip)}" data-tip="${esc(tip)}" data-x="${x + barW / 2}"${i === highlight ? ' class="on"' : ''}><rect class="hit" x="${left + slot * i}" y="${top}" width="${slot}" height="${plotH}"/>${path}<text x="${x + barW / 2}" y="${height - 8}" text-anchor="middle">${esc(name)}</text></g>`;
  }).join('');
  return `<div class="chart${highlight >= 0 ? ' picks' : ''}"><svg viewBox="0 0 ${width} ${height}" role="group" aria-label="${esc(label)}, mm">${grid}${marks}</svg></div>`;
}
const normalChart = p => bars(p.rain.map((v, i) => [MONTHS[i], v, `${MONTHS[i]}: ${fixed(v)} mm`]), `Normal monthly rainfall at ${p.name}`, thisMonth);
const table = (head, rows) => `<div class="scroll"><table><thead><tr>${head.map((h, i) => `<th${i ? ' class="num"' : ''}>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map((c, i) => `<td${i ? ' class="num"' : ''}>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
const facts = rows => `<table>${rows.map(([a, b]) => `<tr><td>${a}</td><td class="num">${b}</td></tr>`).join('')}</table>`;
const big = rows => `<dl class="big">${rows.map(([name, value, unit]) => `<div><dt>${name}</dt><dd>${value} <small>${unit}</small></dd></div>`).join('')}</dl>`;

// ---------------------------------------------------------------- calculators
const calculators = {
  fertiliser(f) {
    const preset = DATA.doses[f.crop];
    const [n, p, k] = preset ? preset.slice(1, 4) : [+f.n, +f.p, +f.k];
    if (!n && !p && !k) return '<h2>Enter your dose</h2><p>Enter the nitrogen, phosphorus and potash dose from your soil test.</p>';
    const area = f.area * DATA.units[f.unit][1];
    const ha = area / 10000;
    const dap = p * ha / 0.46;
    const urea = Math.max(0, n * ha - dap * 0.18) / 0.46;
    const extra = Math.max(0, dap * 0.18 - n * ha);
    return `<h2>For the whole crop</h2>${big([['Urea', fixed(urea, 1), 'kg'], ['DAP', fixed(dap, 1), 'kg'], ['Potash (MOP)', fixed(k * ha / 0.6, 1), 'kg']])}
<p>Put all the DAP and potash in the soil at planting. Split the urea: part at planting or soon after, and the rest in one or two top dressings while the crop is growing. Legumes need little or no urea.</p>
${extra > 0.05 ? `<p>The DAP alone gives ${fixed(extra, 1)} kg more nitrogen than the dose, so you need no urea.</p>` : ''}
<p class="muted">Dose used: ${short(n)}-${short(p)}-${short(k)} kg of N, P₂O₅ and K₂O per hectare.${preset ? ` Source: <a href="${esc(preset[5])}">${esc(preset[4])}</a>.` : ''}</p>
<details><summary>Your land in other units</summary>${facts(Object.values(DATA.units).map(([name, size]) => [name, fixed(area / size, 2)]))}</details>`;
  },
  irrigation(f) {
    const p = place(f.place);
    const m = f.month - 1;
    const kc = DATA.kc[f.crop][{ ini: 1, mid: 2, end: 3 }[f.stage]];
    const [hi, lo] = [p.tmax[m], p.tmin[m]];
    const phi = p.lat * Math.PI / 180;
    const day = DATA.mid_month_day[m];
    const delta = 0.409 * Math.sin(2 * Math.PI / 365 * day - 1.39);
    const ws = Math.acos(-Math.tan(phi) * Math.tan(delta));
    const ra = 24 * 60 / Math.PI * 0.0820 * (1 + 0.033 * Math.cos(2 * Math.PI / 365 * day)) *
      (ws * Math.sin(phi) * Math.sin(delta) + Math.cos(phi) * Math.cos(delta) * Math.sin(ws)) * 0.408;
    const et0 = 0.0023 * ((hi + lo) / 2 + 17.8) * Math.sqrt(Math.max(0, hi - lo)) * ra;
    const use = et0 * kc + (f.crop === 'rice' ? +f.percolation : 0);
    const month = p.rain[m];
    const rain = (month > 75 ? 0.8 * month - 25 : Math.max(0, 0.6 * month - 10)) / DATA.days[m];
    const net = Math.max(0, use - rain);
    const gross = net / DATA.methods[f.method][1];
    const litres = gross * f.area * DATA.units[f.unit][1];
    const rows = [['Each week', grouped(litres * 7), 'litres']];
    if (+f.flow) rows.push(['Pump time each week', fixed(litres * 7 / f.flow / 60, 1), 'hours']);
    rows.push(['Depth a day', fixed(gross, 1), 'mm']);
    return `${net > 0.05 ? `<h2>Water to apply</h2>${big(rows)}
<p>Split this over the week. Water sandy soil little and often, and clay soil less often. Push a stick or your finger 10 cm into the soil first: if it is still moist, wait.</p>
<p><a href="../solar-pump/?litres=${fixed(litres)}">Size a solar pump for this</a></p>`
      : `<h2>Rain normally covers this</h2><p>In a normal year, rain in this month meets the crop's needs at ${esc(p.name)}. Check the soil during dry spells.</p>`}
<details><summary>How we worked it out</summary>${facts([['Reference water use (Hargreaves)', `${fixed(et0, 2)} mm a day`], ['Crop coefficient (FAO 56)', fixed(kc, 2)], ['Crop use, with soil loss for rice', `${fixed(use, 2)} mm a day`], ['Useful rain in a normal year', `${fixed(rain, 2)} mm a day`], ['Still needed by the crop', `${fixed(net, 2)} mm a day`]])}
<p>We add water for losses: furrows and flooding deliver about 60% to the crop, sprinklers 75% and drip 90%. The method is from <a href="https://www.fao.org/4/x0490e/x0490e00.htm">FAO Irrigation and Drainage Paper 56</a>. Weather is the 1991–2020 average at ${esc(p.name)}.</p></details>`;
  },
  solar(f) {
    const hydraulic = 9.81 * f.litres * f.head / 3600;
    const electric = hydraulic / (f.pump_eff / 100);
    return `<h2>You need about</h2>${big([['Solar panels', grouped(electric / (f.sun * 0.75)), 'watts'], ['Pump flow', fixed(f.litres / (f.sun * 60)), 'litres a minute']])}
<p>Before you buy, check that the well or stream can give this much water every day in the driest month. A solar pump costs little to run, so it is easy to pump a source dry.</p>
<details><summary>How we worked it out</summary>${facts([['Energy to lift the water', `${grouped(hydraulic)} Wh a day`], ['Energy the pump draws', `${grouped(electric)} Wh a day`]])}<p>Lifting energy is water weight times height. We divide it by the pump efficiency, then by the sun hours, and add a quarter for heat, dust and wiring losses in the panels.</p></details>`;
  },
};

// Put values from the address into a form. Unknown choices are ignored.
function fill(form) {
  for (const [name, value] of query) {
    const box = form.elements[name];
    if (!box) continue;
    const before = box.value;
    box.value = value;
    if (box.tagName === 'SELECT' && box.selectedIndex < 0) box.value = before;
    box.dispatchEvent(new Event('change'));
  }
}
const remember = form => history.replaceState(null, '', '?' + new URLSearchParams(new FormData(form)));

const tool = $('form[data-tool]');
if (tool) {
  if (tool.elements.month) tool.elements.month.value = thisMonth + 1;
  const run = () => { $('.answer').innerHTML = calculators[tool.dataset.tool](Object.fromEntries(new FormData(tool))); };
  fill(tool);
  if (query.size > 1 && tool.checkValidity()) run();
  tool.addEventListener('submit', event => {
    event.preventDefault();
    run();
    remember(tool);
    $('.answer').scrollIntoView({ block: 'nearest' });
  });
}

// ---------------------------------------------------------------- crop calendar
const inRange = (month, from, to) => from && to && (month - from + 12) % 12 <= (to - from + 12) % 12;
const calendarForm = $('form[data-calendar]');
if (calendarForm) {
  const draw = () => {
    const f = Object.fromEntries(new FormData(calendarForm));
    const rows = DATA.crops.filter(c => c.zone === f.zone && (!f.kind || c.kind === f.kind) && (!f.month || inRange(+f.month, c.sow_from, c.sow_to)));
    document.querySelectorAll('.tabs a').forEach(a => {
      if (a.dataset.zone === f.zone) a.setAttribute('aria-current', 'true');
      else a.removeAttribute('aria-current');
    });
    const now = i => (i === thisMonth ? ' class="now"' : '');
    const sources = [...new Map(rows.map(c => [c.source_name + c.source_link, c])).values()].sort((a, b) => (a.source_name < b.source_name ? -1 : 1));
    $('#calendar').innerHTML = rows.length ? `<div class="key"><span><i class="sow"></i>Sow or plant</span><span><i class="harvest"></i>Harvest</span></div>
<div class="scroll"><table class="calendar"><caption class="skip">Crop calendar, ${esc($('.tabs a[aria-current]').textContent)}</caption><thead><tr><th scope="col">Crop</th>${MONTHS.map((m, i) => `<th scope="col"${now(i)}>${m}</th>`).join('')}</tr></thead><tbody>
${rows.map(c => `<tr><th scope="row">${esc(c.crop)}<span lang="ne">${esc(c.crop_nepali)}</span></th>${MONTHS.map((m, i) => `<td${now(i)}>${inRange(i + 1, c.sow_from, c.sow_to) ? '<i class="sow">Sow</i>' : ''}${inRange(i + 1, c.harvest_from, c.harvest_to) ? '<i class="harvest">Harvest</i>' : ''}</td>`).join('')}</tr>`).join('')}
</tbody></table></div>
<details><summary>Notes and sources</summary><ul>${rows.filter(c => c.note).map(c => `<li><strong>${esc(c.crop)}:</strong> ${esc(c.note)}</li>`).join('')}</ul>
<p>The months come from these publications:</p><ul>${sources.map(c => `<li>${c.source_link ? `<a href="${esc(c.source_link)}">${esc(c.source_name)}</a>` : esc(c.source_name)}</li>`).join('')}</ul></details>`
      : '<p class="empty">No crop in our calendar matches. Choose “All crops” and “Any month” to see every crop for this zone.</p>';
    scrollCalendar();
  };
  document.querySelectorAll('.tabs a').forEach(a => a.addEventListener('click', event => {
    event.preventDefault();
    calendarForm.elements.zone.value = a.dataset.zone;
    draw();
    remember(calendarForm);
  }));
  calendarForm.addEventListener('submit', event => { event.preventDefault(); draw(); remember(calendarForm); });
  const zone = calendarForm.elements.zone.value;
  fill(calendarForm);
  if (![...document.querySelectorAll('.tabs a')].some(a => a.dataset.zone === calendarForm.elements.zone.value)) calendarForm.elements.zone.value = zone;
  draw();
}

// ---------------------------------------------------------------- climate
const dayName = date => new Intl.DateTimeFormat('en-GB', { weekday: 'short', timeZone: 'UTC' }).format(date) + ` ${date.getUTCDate()} ${MONTHS[date.getUTCMonth()]}`;

function assess(days) {
  const L = DATA.levels;
  const dates = rows => rows.slice(0, 4).map(d => dayName(d.date)).join(', ') + (rows.length > 4 ? ` and ${rows.length - 4} more` : '');
  const risks = [];
  const add = (name, level, text, advice = '') => risks.push({ name, level, text, advice });
  const extreme = days.filter(d => d.rain >= L.extreme);
  const heavy = days.filter(d => d.rain >= L.heavy && d.rain < L.extreme);
  if (extreme.length) add('Flood and landslide', 'high', `${L.extreme} mm or more in a day: ${dates(extreme)}.`, 'Follow DHM bulletins and your ward office. Move stored grain, seed and animals to higher ground.');
  else if (heavy.length) add('Flood and landslide', 'watch', `${L.heavy} mm or more in a day: ${dates(heavy)}.`, 'Clear field drains. Hold back fertiliser and spraying until the rain has passed.');
  else add('Flood and landslide', 'low', `No day reaches ${L.heavy} mm.`);
  const veryHot = days.filter(d => d.tmax >= L.very_hot);
  const hot = days.filter(d => d.tmax >= L.hot);
  if (hot.length) add('Heat', veryHot.length ? 'high' : 'watch', `${veryHot.length ? L.very_hot : L.hot}°C or hotter: ${dates(veryHot.length ? veryHot : hot)}.`, 'Irrigate in the early morning or evening. Rice and wheat in flower are the most sensitive.');
  else add('Heat', 'low', `Every day stays below ${L.hot}°C.`);
  const frost = days.filter(d => d.tmin <= 0);
  const cold = days.filter(d => d.tmin <= L.cold);
  if (cold.length) add('Cold and frost', frost.length ? 'high' : 'watch', `${frost.length ? 0 : L.cold}°C or colder at night: ${dates(frost.length ? frost : cold)}.`, 'Cover seedlings overnight. A light evening irrigation can protect potato and vegetables.');
  else add('Cold and frost', 'low', `Every night stays above ${L.cold}°C.`);
  let dry = 0;
  let run = 0;
  for (const d of days) { run = d.rain < L.dry_day ? run + 1 : 0; dry = Math.max(dry, run); }
  if (dry >= L.dry_spell) add('Dry spell', dry >= 14 ? 'high' : 'watch', `${dry} dry days in a row.`, 'Check soil moisture before you irrigate, and mulch vegetables to slow drying.');
  else add('Dry spell', 'low', `The longest dry run is ${dry} day${dry === 1 ? '' : 's'}.`);
  const windy = days.filter(d => d.gust !== null && d.gust >= L.wind);
  if (windy.length) add('Strong wind', 'watch', `Gusts of ${L.wind} km/h or more: ${dates(windy)}.`, 'Stake tall vegetables and secure tunnel plastic.');
  else add('Strong wind', 'low', `No gusts of ${L.wind} km/h or more.`);
  return risks;
}

const placeForm = $('form[data-climate]');
if (placeForm) {
  let latest = 0;
  const draw = async () => {
    const turn = ++latest;
    const p = place(placeForm.elements.place.value);
    const total = sum(p.rain);
    $('#place-name').textContent = `For ${p.name}, ${p.district} District.`;
    $('#normals-source').href = p.source;
    $('#normal').innerHTML = `<h2>A normal year</h2><p>${esc(p.name)} normally gets ${fixed(total)} mm of rain a year. June to September bring ${Math.round(100 * sum(p.rain.slice(5, 9)) / total)}% of it.</p>${normalChart(p)}
<details><summary>Monthly figures</summary>${table(['Month', 'Rain, mm', 'Average high, °C', 'Average low, °C'], MONTHS.map((m, i) => [m, short(p.rain[i]), short(p.tmax[i]), short(p.tmin[i])]))}</details>`;
    $('#normal .chart') && bindChart($('#normal .chart'));
    $('#forecast').innerHTML = '<section><h2>Next 14 days</h2><p class="empty" role="status">Loading the forecast…</p></section>';
    let html;
    try {
      const address = new URL(DATA.forecast_url);
      address.search = new URLSearchParams({ latitude: p.lat, longitude: p.lon, daily: DATA.forecast_fields.join(), timezone: 'Asia/Kathmandu', forecast_days: 14 });
      const reply = await fetch(address, { signal: AbortSignal.timeout(12000), credentials: 'omit', referrerPolicy: 'no-referrer' });
      if (!reply.ok) throw new Error(`Forecast service: ${reply.status}`);
      const { daily } = await reply.json();
      const days = daily.time.map((time, i) => {
        const [rain, chance, tmax, tmin, gust] = DATA.forecast_fields.map(f => daily[f][i]);
        return { date: new Date(`${time}T00:00Z`), rain, chance, tmax, tmin, gust };
      }).filter(d => d.rain !== null && d.tmax !== null && d.tmin !== null);
      if (!days.length) throw new Error('No usable days');
      const word = { high: 'High', watch: 'Watch', low: 'Low' };
      html = `<section><h2>Next 14 days</h2><ul class="risks">${assess(days).map(r => `<li class="${r.level}"><span class="level">${word[r.level]}</span><strong>${r.name}</strong><p>${r.text}${r.advice ? ` ${r.advice}` : ''}</p></li>`).join('')}</ul></section>
<section><h2>Forecast rain, ${short(sum(days.map(d => d.rain)))} mm in total</h2>${bars(days.map(d => [d.date.getUTCDate(), d.rain, `${dayName(d.date)}: ${fixed(d.rain)} mm`]), `Forecast daily rainfall at ${p.name}`, -1, 210)}
<details><summary>Daily figures</summary>${table(['Day', 'Rain, mm', 'Chance of rain', 'High, °C', 'Low, °C', 'Gusts, km/h'], days.map(d => [dayName(d.date), short(d.rain), d.chance === null ? '' : `${d.chance}%`, fixed(d.tmax), fixed(d.tmin), d.gust === null ? '' : fixed(d.gust)]))}</details></section>`;
    } catch (error) {
      console.warn(error);
      html = '<section><h2>Next 14 days</h2><p class="empty">The forecast service can\'t be reached right now. Please try again in a few minutes. Normal rainfall is below, and official warnings are at <a href="https://dhm.gov.np/">dhm.gov.np</a>.</p></section>';
    }
    if (turn !== latest) return;  // another place was chosen meanwhile
    $('#forecast').innerHTML = html;
    const chart = $('#forecast .chart');
    if (chart) bindChart(chart);
  };
  placeForm.addEventListener('submit', event => { event.preventDefault(); draw(); remember(placeForm); });
  const box = placeForm.elements.place;
  const wanted = query.get('place');
  if ([...box.options].some(o => o.value === wanted)) box.value = wanted;
  draw();
}

// ---------------------------------------------------------------- home and contact
const normal = $('#rain-now');
if (normal) {
  const p = place('itahari');
  const month = new Intl.DateTimeFormat('en-GB', { month: 'long', timeZone: 'UTC' }).format(nepal);
  normal.querySelector('h2').textContent = `Normal rainfall in ${month}, ${p.name}`;
  normal.querySelector('.figure-line').textContent = `${short(p.rain[thisMonth])} mm`;
  normal.querySelector('.chart').outerHTML = normalChart(p);
  bindChart(normal.querySelector('.chart'));
}
// Links such as "Tell us" pass a subject to the contact page.
const subject = query.get('subject');
if (subject) {
  document.querySelectorAll('a[data-mail]').forEach(a => {
    const address = new URL(a.href);
    const name = a.dataset.mail;
    address.search = address.search.replace(new RegExp(`([?&]${name}=)[^&]*`), (_, start) => start + encodeURIComponent(subject.slice(0, 140)));
    a.href = address;
  });
}
