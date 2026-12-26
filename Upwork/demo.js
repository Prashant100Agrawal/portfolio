'use strict';
document.querySelectorAll('.interactive-demo').forEach(demo => {
  const buttons = Array.from(demo.querySelectorAll('[data-select]'));
  const items = Array.from(demo.querySelectorAll('[data-viz]'));
  const value = demo.querySelector('.viz-value');
  const description = demo.querySelector('.viz-description');
  buttons.forEach(button => button.addEventListener('click', () => {
    const selected = button.dataset.select;
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b === button)));
    items.forEach(item => item.classList.toggle('is-active', item.dataset.viz === selected));
    value.textContent = button.dataset.value;
    description.textContent = button.dataset.desc;
  }));
});
