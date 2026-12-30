'use strict';
const menu = document.querySelector('.side .menu');
menu?.addEventListener('click', () => {
  const open = document.querySelector('.side nav').classList.toggle('open');
  menu.setAttribute('aria-expanded', open);
});

// Formatting buttons above long text boxes. They write simple Markdown.
const wrap = (box, before, after, sample) => {
  const { selectionStart: a, selectionEnd: b, value } = box;
  const picked = value.slice(a, b) || sample;
  box.setRangeText(before + picked + after, a, b, 'end');
  box.setSelectionRange(a + before.length, a + before.length + picked.length);
  box.focus();
};
const lines = (box, prefix, sample) => {
  const start = box.value.lastIndexOf('\n', box.selectionStart - 1) + 1;
  const picked = box.value.slice(start, box.selectionEnd) || sample;
  const gap = start > 0 && box.value.slice(start - 2, start) !== '\n\n' ? '\n' : '';
  box.setRangeText(gap + picked.split('\n').map(l => prefix + l).join('\n'), start, box.selectionEnd, 'end');
  box.focus();
};
const tools = {
  Bold: box => wrap(box, '**', '**', 'bold text'),
  Heading: box => lines(box, '## ', 'Heading'),
  List: box => lines(box, '- ', 'First point'),
  Link: box => wrap(box, '[', '](https://)', 'link text'),
};
document.querySelectorAll('textarea[data-editor]').forEach(box => {
  const bar = document.createElement('div');
  bar.className = 'toolbar';
  for (const [name, run] of Object.entries(tools)) {
    const button = document.createElement('button');
    button.type = 'button';
    button.textContent = name;
    button.addEventListener('click', () => run(box));
    bar.append(button);
  }
  box.before(bar);
});

// Show a chosen photo before it is saved.
document.querySelectorAll('input[type=file][accept^="image"]').forEach(input =>
  input.addEventListener('change', () => {
    input.parentElement.querySelector('.preview.fresh')?.remove();
    const file = input.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const image = new Image();
      image.className = 'preview fresh';
      image.alt = 'Chosen photo';
      image.src = reader.result;
      input.after(image);
    };
    reader.readAsDataURL(file);
  }));

// Warn before leaving a page with unsaved changes.
let dirty = false;
document.querySelectorAll('form[data-guard]').forEach(form => {
  form.addEventListener('input', () => { dirty = true; });
  form.addEventListener('submit', () => { dirty = false; });
});
addEventListener('beforeunload', event => { if (dirty) event.preventDefault(); });
