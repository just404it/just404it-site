(() => {
  // Apply a saved choice before the first paint. A fresh visit always starts dark.
  const system = matchMedia('(prefers-color-scheme: light)');
  let choice = 'dark';
  try {
    choice = localStorage.getItem('just404it-appearance') || choice;
  } catch { /* Reader storage can be disabled. */ }
  function set(value) {
    choice = ['dark', 'light', 'system'].includes(value) ? value : 'dark';
    const light = choice === 'system' ? system.matches : choice === 'light';
    document.documentElement.dataset.theme = light ? 'light' : 'dark';
    document.querySelector('meta[name="theme-color"]').content = light ? '#f8f3eb' : '#15121f';
    document.querySelectorAll('[data-pref]').forEach(button => {
      button.setAttribute('aria-pressed', String(button.dataset.pref === choice));
    });
  }
  set(choice);
  system.addEventListener?.('change', () => { if (choice === 'system') set(choice); });
  document.addEventListener('DOMContentLoaded', () => {
    set(choice);
    document.querySelectorAll('[data-pref]').forEach(button => {
      button.addEventListener('click', () => {
        set(button.dataset.pref);
        try { localStorage.setItem('just404it-appearance', choice); } catch {}
      });
    });
  });
})();
