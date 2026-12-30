(() => {
  'use strict';
  const $ = (selector, parent = document) => parent.querySelector(selector);
  const mobile = matchMedia('(max-width: 740px)');
  const menuButton = $('#menu-toggle');
  const menu = $('#menu');
  const themeButton = $('#appearance');
  const themes = $('#themes');

  function disclose(button, panel, show) {
    button.setAttribute('aria-expanded', String(show));
    panel.hidden = !show;
  }
  function closeMenu() {
    if (mobile.matches) disclose(menuButton, menu, false);
  }
  function closeThemes() {
    disclose(themeButton, themes, false);
  }
  function updateNavigation() {
    menuButton.hidden = !mobile.matches;
    disclose(menuButton, menu, !mobile.matches);
  }
  $('.appearance').hidden = false;
  updateNavigation();
  mobile.addEventListener?.('change', updateNavigation);
  menuButton.addEventListener('click', () => {
    closeThemes();
    disclose(menuButton, menu, menu.hidden);
    if (!menu.hidden) $('a', menu).focus({ preventScroll: true });
  });
  themeButton.addEventListener('click', () => {
    closeMenu();
    disclose(themeButton, themes, themes.hidden);
    if (!themes.hidden) $('button[aria-pressed="true"]', themes).focus({ preventScroll: true });
  });
  themes.addEventListener('click', e => {
    if (!e.target.closest('button')) return;
    closeThemes();
    themeButton.focus({ preventScroll: true });
  });
  document.addEventListener('click', event => {
    if (!event.target.closest('.appearance')) closeThemes();
    if (!event.target.closest('#menu-toggle')) closeMenu();
  });
  document.addEventListener('focusin', event => {
    if (!event.target.closest('.appearance')) closeThemes();
    if (!event.target.closest('#menu, #menu-toggle')) closeMenu();
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    if (!themes.hidden) { closeThemes(); themeButton.focus(); }
    else if (mobile.matches && !menu.hidden) { closeMenu(); menuButton.focus(); }
  });

  const shelf = $('.shelf');
  if (!shelf) return;
  if (location.hash === '#selected') $('#work').scrollIntoView();
  const slides = [...shelf.querySelectorAll('.slide')];
  const controls = $('.slide-controls', shelf);
  const counter = $('#counter');
  let at = 0;
  const number = n => String(n).padStart(2, '0');
  function move(step) {
    const focusOnSlide = slides[at].contains(document.activeElement);
    at = (at + step + slides.length) % slides.length;
    slides.forEach((slide, i) => { slide.hidden = i !== at; });
    counter.textContent = number(at + 1) + ' / ' + number(slides.length);
    if (focusOnSlide) $('.show-art', slides[at]).focus({ preventScroll: true });
  }
  controls.hidden = false;
  controls.querySelectorAll('button').forEach(button => {
    button.addEventListener('click', () => move(Number(button.dataset.delta)));
  });
  shelf.addEventListener('keydown', e => {
    if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      e.preventDefault();
      move(e.key === 'ArrowRight' ? 1 : -1);
    }
  });
  let start, swipe = false;
  shelf.addEventListener('touchstart', e => {
    swipe = false;
    start = e.touches.length === 1 && e.target.closest('.show-art') ? e.touches[0] : null;
  }, { passive: true });
  shelf.addEventListener('touchcancel', () => { start = null; });
  shelf.addEventListener('touchend', e => {
    if (!start) return;
    const x = e.changedTouches[0].pageX - start.pageX;
    const y = e.changedTouches[0].pageY - start.pageY;
    start = null;
    if (Math.abs(x) > 45 && Math.abs(x) > Math.abs(y) * 1.75) {
      swipe = true;
      move(x < 0 ? 1 : -1);
    }
  }, { passive: true });
  shelf.addEventListener('click', e => {
    if (swipe && e.detail && e.target.closest('.show-art')) e.preventDefault();
    swipe = false;
  }, true);
})();
