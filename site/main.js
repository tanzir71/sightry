// Landing page behaviour: the mobile menu and a one-open-at-a-time FAQ.
const nav = document.querySelector('.nav');
const menu = document.querySelector('.nav-menu');
if (nav && menu) {
  menu.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    menu.setAttribute('aria-expanded', String(open));
  });
}

for (const detail of document.querySelectorAll('.faq-list details')) {
  detail.addEventListener('toggle', () => {
    const use = detail.querySelector('summary use');
    if (use) use.setAttribute('href', `assets/icons.svg#${detail.open ? 'x' : 'arrow-right'}`);
    if (!detail.open) return;
    for (const other of document.querySelectorAll('.faq-list details[open]')) {
      if (other !== detail) other.open = false;
    }
  });
}
