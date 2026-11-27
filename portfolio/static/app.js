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

// Accessible, manually controlled project coverflow. No auto-advance.
(() => {
  const gallery=document.querySelector('.work-gallery');
  if(!gallery)return;
  const slides=Array.from(gallery.querySelectorAll('.gallery-item'));
  const prev=gallery.querySelector('.gallery-prev'),next=gallery.querySelector('.gallery-next');
  let active=0;
  const show=index=>{
    active=(index+slides.length)%slides.length;
    slides.forEach((slide,i)=>{
      const current=i===active, before=slides.length>2&&i===(active-1+slides.length)%slides.length, after=slides.length>1&&i===(active+1)%slides.length;
      slide.classList.toggle('is-active',current);slide.classList.toggle('is-prev',before);slide.classList.toggle('is-next',after);
      const art=slide.querySelector('button');art.setAttribute('aria-pressed',String(current));art.tabIndex=current||before||after?0:-1;
      slide.querySelector('.gallery-details').hidden=!current;
    });
    gallery.querySelector('.gallery-count').textContent=`${String(active+1).padStart(2,'0')} / ${String(slides.length).padStart(2,'0')}`;
  };
  slides.forEach((slide,i)=>slide.querySelector('button').addEventListener('click',()=>show(i)));
  prev.addEventListener('click',()=>show(active-1));next.addEventListener('click',()=>show(active+1));
  gallery.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(active+(e.key==='ArrowRight'?1:-1));(e.key==='ArrowRight'?next:prev).focus();}});
  gallery.querySelectorAll('.gallery-details a').forEach(a=>a.addEventListener('click',()=>{const all=document.querySelector('.filter[data-filter="all"]');if(all)all.click();const search=document.querySelector('#project-search');if(search){search.value='';search.dispatchEvent(new Event('input'));}}));
  prev.disabled=next.disabled=slides.length<2;show(0);
})();

(() => {
  const button=document.querySelector('.motion-toggle'), name=document.querySelector('.hero-name-outline');
  if(!button||!name)return;
  button.addEventListener('click',()=>{
    const paused=name.classList.toggle('motion-paused');
    button.setAttribute('aria-pressed',String(paused));
    button.setAttribute('aria-label',paused?'Resume name animation':'Pause name animation');
    button.title=paused?'Resume name animation':'Pause name animation';button.textContent=paused?'▶':'Ⅱ';
  });
})();
