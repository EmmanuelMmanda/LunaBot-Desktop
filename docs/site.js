const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => document.querySelectorAll(selector);
const root = document.documentElement;
const base = new URL('.', document.currentScript.src);
const appearance = $('#site-theme');
const systemTheme = matchMedia('(prefers-color-scheme: dark)');
try {
  const stored = localStorage.getItem('lunabot-site-theme');
  if (['light', 'dark'].includes(stored)) appearance.value = stored;
} catch {
  /* Use system appearance when storage is unavailable. */
}
function setTheme() {
  const system = systemTheme.matches ? 'dark' : 'light';
  root.dataset.theme = appearance.value === 'system' ? system : appearance.value;
}
setTheme();
systemTheme.addEventListener('change', setTheme);
appearance.addEventListener('change', () => {
  setTheme();
  try {
    localStorage.setItem('lunabot-site-theme', appearance.value);
  } catch {}
});
appearance.parentElement.hidden = false;
root.classList.add('js');

// Support links to the original single-page guide.
if (location.pathname.endsWith('/guide.html')) {
  const legacy = {
    install: 'install',
    overview: 'overview',
    charts: 'charts',
    trading: 'trading',
    manual: 'trading#market',
    strategies: 'strategies',
    connected: 'connected-apps',
    reports: 'reports',
    activation: 'settings#activation',
    help: 'settings#support',
  };
  function followLegacyAnchor() {
    const key = location.hash.slice(1);
    if (Object.hasOwn(legacy, key)) {
      const [slug, id] = legacy[key].split('#');
      location.replace('guides/' + slug + '.html' + (id ? '#' + id : ''));
    }
  }
  followLegacyAnchor();
  window.addEventListener('hashchange', followLegacyAnchor);
}

const menu = $('.menu-toggle');
const nav = $('#primary-nav');
function toggleMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.classList.toggle('open', open);
}
menu.hidden = false;
menu.addEventListener('click', () => toggleMenu(!nav.classList.contains('open')));
function closeOutside(event) {
  if (!nav.contains(event.target) && !menu.contains(event.target)) toggleMenu(false);
}
document.addEventListener('focusin', closeOutside);
document.addEventListener('click', closeOutside);
document.addEventListener('keydown', (event) => {
  if (event.key === 'Escape' && nav.classList.contains('open')) {
    toggleMenu(false);
    menu.focus();
  }
});
matchMedia('(min-width: 861px)').addEventListener('change', () => toggleMenu(false));

for (const dialog of $$('dialog')) {
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', (event) => {
    const box = dialog.getBoundingClientRect();
    if (
      event.target === dialog &&
      (event.clientX < box.left ||
        event.clientX > box.right ||
        event.clientY < box.top ||
        event.clientY > box.bottom)
    )
      dialog.close();
  });
}

const switcher = $('.switcher');
if (switcher) {
  switcher.hidden = false;
  const buttons = switcher.querySelectorAll('button');
  for (const button of buttons) {
    button.addEventListener('click', () => {
      for (const option of buttons) {
        option.setAttribute('aria-pressed', String(option === button));
        document.getElementById(option.getAttribute('aria-controls')).hidden = option !== button;
      }
    });
  }
}
for (const link of $$('.image-open')) {
  link.addEventListener('click', (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const viewer = $('#image-dialog');
    if (!viewer.showModal) return;
    event.preventDefault();
    const source = link.querySelector('img');
    const caption = link.closest('figure').querySelector('figcaption');
    $('#image-title').textContent = source.alt;
    $('#image-full').src = source.src;
    $('#image-caption').textContent = (caption.querySelector('span') || caption).textContent;
    $('#image-zoom').setAttribute('aria-pressed', 'false');
    $('.image-scroll').classList.remove('actual-size');
    viewer.showModal();
    $('.image-scroll').scrollTo(0, 0);
  });
}

const sections = $$('.docs-layout .article > section');
if (sections.length) {
  const links = $$('.page-toc nav a');
  let selected;
  function updateSection() {
    let active = 0;
    sections.forEach((section, index) => {
      if (section.getBoundingClientRect().top <= 116) active = index;
    });
    if (scrollY + innerHeight >= root.scrollHeight - 1) active = links.length - 1;
    if (selected === links[active]) return;
    selected?.removeAttribute('aria-current');
    selected = links[active];
    selected.setAttribute('aria-current', 'location');
  }
  updateSection();
  document.addEventListener('scroll', updateSection, { passive: true });
  window.addEventListener('resize', updateSection);
}

const search = $('#search-dialog');
const field = $('#guide-search');
const results = $('#guide-matches');
const statusLabel = $('#search-status');
let index;
let loading;

function words(value) {
  return value.toLowerCase().match(/[a-z0-9]+/g) || [];
}
function score(topic, terms) {
  let points = 0;
  for (const term of terms) {
    const part = topic.tokens.findIndex((list) => list.some((word) => word.startsWith(term)));
    if (part < 0) return 0;
    points += [8, 4, 1][part];
  }
  return points;
}
function filterGuides() {
  if (!index) return;
  const terms = words(field.value);
  results.replaceChildren();
  const matches = terms.length
    ? index
        .map((topic) => ({ topic, rank: score(topic, terms) }))
        .filter((match) => match.rank)
        .sort((a, b) => b.rank - a.rank)
        .map((match) => match.topic)
    : index.filter((topic) => !topic.anchor);
  statusLabel.textContent = !terms.length
    ? 'All guides'
    : matches.length
      ? matches.length + (matches.length === 1 ? ' match' : ' matches')
      : 'No matches. Try “MT5”, “PIN” or “backtest”.';
  for (const topic of matches) {
    const item = document.createElement('a');
    const heading = document.createElement('strong');
    const detail = document.createElement('small');
    heading.textContent = topic.heading;
    detail.textContent = topic.detail;
    item.href = new URL('guides/' + topic.slug + '.html' + (topic.anchor ? '#' + topic.anchor : ''), base);
    item.append(heading, detail);
    results.append(item);
  }
  results.scrollTop = 0;
}

async function showSearch() {
  if (document.activeElement === document.body) $('[data-search]').focus({ preventScroll: true });
  search.showModal();
  field.focus();
  field.select();
  if (loading) return;
  if (!index) {
    statusLabel.textContent = 'Loading guides…';
    loading = true;
    try {
      const response = await fetch(new URL('search.json', base));
      if (!response.ok) throw Error();
      const guides = await response.json();
      index = guides.flatMap(({ slug, title, summary, topics }) =>
        [['', title, summary], ...topics].map(([anchor, heading, body]) => ({
          slug,
          anchor,
          heading,
          detail: anchor ? title : summary,
          tokens: [words(heading), words(slug + ' ' + title), words(body)],
        })),
      );
    } catch {
      statusLabel.textContent = 'Search is unavailable. Browse all guides or reopen search to retry.';
      return;
    } finally {
      loading = false;
    }
  }
  filterGuides();
}

for (const trigger of $$('[data-search]')) {
  trigger.hidden = !search.showModal;
  trigger.addEventListener('click', showSearch);
}
document.addEventListener('keydown', (event) => {
  if ($('dialog[open]') || event.target.matches('input,textarea,select,[contenteditable]')) return;
  if (
    search.showModal &&
    !event.altKey &&
    ((event.key === '/' && !event.ctrlKey && !event.metaKey) ||
      (event.key.toLowerCase() === 'k' && (event.ctrlKey || event.metaKey)))
  ) {
    event.preventDefault();
    showSearch();
  }
});
field.addEventListener('input', filterGuides);
results.addEventListener('click', (event) => {
  if (event.target.closest('a')) search.close();
});
search.addEventListener('keydown', (event) => {
  if (event.key === 'Escape') {
    event.preventDefault();
    search.close();
    return;
  }
  const link = event.target.closest('#guide-matches a');
  if (event.key === 'Enter' && event.target === field) results.firstElementChild?.click();
  if (event.key === 'ArrowDown' && (link || event.target === field)) {
    event.preventDefault();
    (link ? link.nextElementSibling : results.firstElementChild)?.focus();
  }
  if (event.key === 'ArrowUp' && link) {
    event.preventDefault();
    (link.previousElementSibling || field).focus();
  }
});

// Preserve natural pixels when inspecting controls in a large screenshot.
$('#image-zoom').addEventListener('click', (event) => {
  const zoomed = $('.image-scroll').classList.toggle('actual-size');
  event.currentTarget.setAttribute('aria-pressed', String(zoomed));
  $('.image-scroll').scrollTo(0, 0);
});
