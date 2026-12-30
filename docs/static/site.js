'use strict';
const menu = document.querySelector('.menu');
const nav = document.querySelector('.nav');
menu?.addEventListener('click', () => {
  const open = nav.classList.toggle('open');
  menu.setAttribute('aria-expanded', open);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && nav?.classList.contains('open')) {
    menu.click();
    menu.focus();
  }
});

// Dropdowns marked data-auto send their form as soon as they change.
document.querySelectorAll('form[data-auto]').forEach(form =>
  form.addEventListener('change', () => form.requestSubmit()));

// Stop double sends, and say what is happening. Reset when the page is shown again.
document.querySelectorAll('form[data-busy]').forEach(form => {
  const button = form.querySelector('button[type=submit]');
  const label = button.textContent;
  form.addEventListener('submit', () => {
    button.disabled = true;
    button.textContent = form.dataset.busy;
  });
  addEventListener('pageshow', () => {
    button.disabled = false;
    button.textContent = label;
  });
});

// Chart values on hover, tap or keyboard focus.
function bindChart(chart) {
  const svg = chart.querySelector('svg');
  const tip = document.createElement('div');
  tip.className = 'tip';
  tip.hidden = true;
  chart.append(tip);
  chart.querySelectorAll('g[data-tip]').forEach(mark => {
    const show = () => {
      tip.textContent = mark.dataset.tip;
      tip.hidden = false;
      const x = mark.dataset.x / svg.viewBox.baseVal.width * chart.clientWidth;
      const half = tip.offsetWidth / 2;
      tip.style.left = Math.min(chart.clientWidth - half, Math.max(half, x)) + 'px';
    };
    mark.addEventListener('pointerenter', show);
    mark.addEventListener('focus', show);
    mark.addEventListener('pointerleave', () => { tip.hidden = true; });
    mark.addEventListener('blur', () => { tip.hidden = true; });
  });
}
document.querySelectorAll('.chart').forEach(bindChart);

document.querySelectorAll('[data-example]').forEach(button =>
  button.addEventListener('click', () => {
    const box = document.querySelector('#id_question');
    box.value = button.textContent.trim();
    box.focus();
  }));

document.querySelectorAll('[data-print]').forEach(b => b.addEventListener('click', () => print()));

// Show the N, P and K boxes only for "Another crop or my soil test".
const crop = document.querySelector('[data-custom-crop] #id_crop');
if (crop) {
  const boxes = ['n', 'p', 'k'].map(k => document.querySelector(`#id_${k}`).closest('.field'));
  const sync = () => boxes.forEach(b => { b.hidden = crop.value !== 'custom'; });
  crop.addEventListener('change', sync);
  sync();
}
// Show the soil loss box only for rice.
const water = document.querySelector('[data-rice] #id_crop');
if (water) {
  const box = document.querySelector('#id_percolation').closest('.field');
  const sync = () => { box.hidden = water.value !== 'rice'; };
  water.addEventListener('change', sync);
  sync();
}
// On a phone, start the crop calendar at the current month.
function scrollCalendar() {
  const calendar = document.querySelector('.calendar');
  if (!calendar) return;
  const now = calendar.querySelector('th.now');
  const first = calendar.querySelector('th');
  calendar.parentElement.scrollLeft = now.offsetLeft - first.offsetWidth - now.offsetWidth;
}
scrollCalendar();
