(() => {
  const root = document.documentElement;
  let theme = 'dark';
  try { theme = localStorage.getItem('folio-theme') === 'light' ? 'light' : 'dark'; } catch (_) {}
  const apply = () => {
    root.dataset.theme = theme;
    document.querySelectorAll('.theme-toggle').forEach(b => {
      b.setAttribute('aria-label', `Switch to ${theme === 'dark' ? 'light' : 'dark'} theme`);
      b.textContent = theme === 'dark' ? '☼' : '◐';
    });
  };
  apply();
  document.querySelectorAll('.theme-toggle').forEach(b => b.addEventListener('click', () => {
    theme = theme === 'dark' ? 'light' : 'dark';
    try { localStorage.setItem('folio-theme', theme); } catch (_) {}
    apply();
  }));
  const menu = document.querySelector('.menu-toggle'), nav = document.querySelector('#site-nav');
  if (menu && nav) {
    menu.addEventListener('click', () => { const open = menu.getAttribute('aria-expanded') !== 'true'; menu.setAttribute('aria-expanded', String(open)); nav.classList.toggle('open', open); });
    nav.querySelectorAll('a').forEach(a => a.addEventListener('click', () => { menu.setAttribute('aria-expanded','false'); nav.classList.remove('open'); }));
  }
  document.querySelectorAll('.filter').forEach(button => button.addEventListener('click', () => {
    document.querySelectorAll('.filter').forEach(b => { b.classList.toggle('active', b === button); b.setAttribute('aria-pressed', String(b === button)); });
    document.querySelectorAll('.project-card').forEach(card => { card.hidden = button.dataset.filter !== 'all' && card.dataset.category !== button.dataset.filter; });
  }));
  document.querySelectorAll('form[data-confirm]').forEach(form => form.addEventListener('submit', e => { if (!window.confirm(form.dataset.confirm)) e.preventDefault(); }));
  document.querySelectorAll('.project-image').forEach(img => { const fail = () => { img.hidden = true; }; img.addEventListener('error',fail); if (img.complete && !img.naturalWidth) fail(); });
  if (document.querySelector('#contact .form-error')) document.querySelector('#contact').scrollIntoView();
})();

(() => {
  const search = document.querySelector('#project-search');
  if (search) {
    const update = () => {
      const selected = document.querySelector('.filter.active')?.dataset.filter || 'all';
      const query = search.value.trim().toLowerCase();
      let count = 0;
      document.querySelectorAll('.project-card').forEach(card => {
        card.hidden = (selected !== 'all' && selected !== card.dataset.category) || !card.textContent.toLowerCase().includes(query);
        if (!card.hidden) count++;
      });
      document.querySelector('#project-empty').hidden = count !== 0;
    };
    search.addEventListener('input', update);
    document.querySelectorAll('.filter').forEach(button => button.addEventListener('click', update));
  }
  const photoForm = document.querySelector('#photo-form');
  if (photoForm) photoForm.addEventListener('submit', async event => {
    event.preventDefault();
    const file = document.querySelector('#photo-file').files[0];
    const status = document.querySelector('#photo-status');
    const button = photoForm.querySelector('button');
    if (!file || file.size > 8 * 1024 * 1024 || !['image/jpeg','image/png','image/webp'].includes(file.type)) {status.textContent='Choose a JPG, PNG or WebP file under 8 MB.';return;}
    button.disabled = true; status.textContent='Uploading photo…';
    try {
      const response = await fetch('/admin/photo', {method:'POST', headers:{'Content-Type':file.type,'X-CSRF-Token':photoForm.querySelector('[name=csrf]').value},body:file});
      if (!response.ok) throw new Error(response.status === 401 ? 'Session expired. Sign in again.' : 'Upload failed. Check your image and try again.');
      location.href='/admin/photo';
    } catch (error) {status.textContent=error.message;button.disabled=false;}
  });
  let prompt = null;
  const install = document.querySelector('.install-toggle');
  const dialog = document.querySelector('#install-dialog');
  if (install && dialog) {
    window.addEventListener('beforeinstallprompt', event => {event.preventDefault();prompt=event;});
    const standalone = () => window.matchMedia('(display-mode: standalone)').matches || navigator.standalone === true;
    install.hidden=standalone();
    window.addEventListener('appinstalled', () => {prompt=null;install.hidden=true;});
    install.addEventListener('click', async () => {
      if (prompt) {const saved=prompt;prompt=null;try {await saved.prompt();await saved.userChoice;return;} catch (_) {}}
      if (dialog.showModal) dialog.showModal(); else dialog.setAttribute('open','');
    });
    dialog.querySelector('.close-install').addEventListener('click', () => {if(dialog.close)dialog.close();else dialog.removeAttribute('open');});
  }
  if ('serviceWorker' in navigator && window.isSecureContext) navigator.serviceWorker.register('/sw.js').catch(() => {});
})();
