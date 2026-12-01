// Mobile menu
document.querySelector('.menu-toggle')?.addEventListener('click', (e) => {
  const open = document.body.classList.toggle('nav-open');
  e.currentTarget.setAttribute('aria-expanded', open);
});

// Back-to-top button
const toTop = document.querySelector('.to-top');
if (toTop) {
  const onScroll = () => toTop.classList.toggle('show', window.scrollY > 600);
  window.addEventListener('scroll', onScroll, { passive: true });
  toTop.addEventListener('click', (e) => { e.preventDefault(); window.scrollTo({ top: 0, behavior: 'smooth' }); });
}

// Lightbox for images marked data-lightbox
const box = document.querySelector('.lightbox');
if (box) {
  const img = box.querySelector('img'), cap = box.querySelector('p');
  const close = () => { box.hidden = true; img.src = ''; };
  document.querySelectorAll('a[data-lightbox]').forEach((a) => a.addEventListener('click', (e) => {
    e.preventDefault();
    img.src = a.href;
    const inner = a.querySelector('img');
    img.alt = inner ? inner.alt : '';
    cap.textContent = a.closest('figure')?.querySelector('figcaption')?.textContent || '';
    box.hidden = false;
  }));
  box.addEventListener('click', (e) => { if (e.target !== img) close(); });
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape') close(); });
}

// Project filters
const chips = document.querySelectorAll('.filters .chip');
chips.forEach((chip) => chip.addEventListener('click', () => {
  chips.forEach((c) => c.classList.toggle('on', c === chip));
  const f = chip.dataset.filter;
  document.querySelectorAll('.card-grid .card').forEach((card) => {
    card.hidden = f !== 'all' && card.dataset.cat !== f;
  });
}));

// Course search
const cs = document.querySelector('.course-search');
if (cs) {
  const rows = [...document.querySelectorAll('.courses tbody tr')];
  const count = document.querySelector('.course-count');
  cs.addEventListener('input', () => {
    const q = cs.value.trim().toLowerCase();
    let n = 0;
    rows.forEach((r) => { const show = !q || r.textContent.toLowerCase().includes(q); r.hidden = !show; if (show) n++; });
    count.textContent = n + (n === 1 ? ' course' : ' courses');
  });
}
