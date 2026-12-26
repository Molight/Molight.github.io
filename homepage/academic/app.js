'use strict';
const root = document.documentElement;

// Keep the public profile in English while linking back to the visitor's portal.
const source = document.referrer && new URL(document.referrer);
if (source && source.origin === location.origin) {
  let chinese = source.pathname.startsWith('/zh/');
  if (/^\/(academic|talks)\//.test(source.pathname)) {
    try { chinese = sessionStorage.getItem('molight.locale') === 'zh'; } catch {}
  }
  if (chinese) {
    for (const link of document.querySelectorAll('a[data-portal]')) {
      link.setAttribute('href', '/zh' + link.pathname);
      link.hreflang = 'zh';
    }
    document.querySelector('.portal-return span').append(' · 中文');
  }
}

const theme = document.querySelector('#theme');
theme.hidden = false;
theme.setAttribute('aria-pressed', String(root.dataset.theme === 'dark'));
theme.addEventListener('click', () => {
  root.dataset.theme = root.dataset.theme === 'dark' ? 'light' : 'dark';
  theme.setAttribute('aria-pressed', String(root.dataset.theme === 'dark'));
  try { localStorage.setItem('theme', root.dataset.theme); } catch {}
});
document.querySelector('#copyright-year').textContent = new Date().getFullYear();

const copy = document.querySelector('#copy-email');
if (navigator.clipboard?.writeText) {
  copy.hidden = false;
  let timer;
  copy.addEventListener('click', async () => {
    const status = document.querySelector('#copy-status');
    const mail = document.querySelector('.email a').textContent;
    try {
      await navigator.clipboard.writeText(mail);
      status.textContent = 'Email copied';
    } catch { status.textContent = 'Select the address to copy it'; }
    clearTimeout(timer);
    timer = setTimeout(() => { status.textContent = ''; }, 2600);
  });
}

const links = [...document.querySelectorAll('nav a[href^="#"]')];
if (links.length) {
  const sections = links.map(link => document.querySelector(link.hash));
  function trackSection() {
    const edge = document.querySelector('header').getBoundingClientRect().bottom + 56;
    let index = 0;
    sections.forEach((section, i) => {
      if (section.getBoundingClientRect().top <= edge) index = i;
    });
    if (window.innerHeight + scrollY >= root.scrollHeight - 2) index = links.length - 1;
    links.forEach((link,i) => {
      if (index === i) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    });
  }
  addEventListener('scroll', trackSection, {passive:true});
  addEventListener('resize', trackSection);
  trackSection();
}

const search = document.querySelector('#paper-search');
if (search) {
  const filters = document.querySelectorAll('#toolbar button');
  const papers = [...document.querySelectorAll('#publication-list article')];
  const normalize = s => s.toLowerCase().replace(/[.,;\s–-]+/g, ' ').trim();
  const records = papers.map(p => normalize([...p.children].map(n => n.textContent).join(' ')));
  let year = 'All';
  function filter() {
    const words = normalize(search.value).split(' ');
    let total = 0;
    papers.forEach((p,i) => {
      p.hidden = (year !== 'All' && p.dataset.year !== year) || !words.every(w => records[i].includes(w));
      if (!p.hidden) total++;
    });
    document.querySelector('#publication-count').textContent = total ?
      'Showing ' + total + ' of ' + papers.length + ' publications' : 'No matches. Try another year or keyword.';
  }
  filters.forEach(button => button.addEventListener('click', () => {
    year = button.textContent;
    filters.forEach(b => b.setAttribute('aria-pressed', String(button === b)));
    filter();
  }));
  search.addEventListener('input', filter);
  document.querySelector('#toolbar').hidden = false;
  filter();
}
