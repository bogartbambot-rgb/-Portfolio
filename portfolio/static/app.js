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
      const kind = document.querySelector('.archive-mode [aria-pressed="true"]')?.dataset.kind || 'all';
      let count = 0;
      document.querySelectorAll('.project-card').forEach(card => {
        card.hidden = (kind !== 'all' && kind !== card.dataset.kind) || (selected !== 'all' && selected !== card.dataset.category) || !card.textContent.toLowerCase().includes(query);
        if (!card.hidden) count++;
      });
      document.querySelector('#project-empty').hidden = count !== 0;
    };
    search.addEventListener('input', update);
    document.querySelectorAll('.archive-mode button').forEach(button => button.addEventListener('click', () => { document.querySelectorAll('.archive-mode button').forEach(b=>b.setAttribute('aria-pressed',String(b===button))); const title=document.querySelector('#archive-title'); if(title)title.textContent=button.dataset.kind==='digital'?'Digital projects.':button.dataset.kind==='technical'?'Technical projects.':'Project archive.'; const all=document.querySelector('.filter[data-filter="all"]');if(all)all.click();update(); }));
    document.querySelectorAll('.archive-view button').forEach(button => button.addEventListener('click', () => { document.querySelectorAll('.archive-view button').forEach(b=>b.setAttribute('aria-pressed',String(b===button))); document.querySelector('.project-grid').classList.toggle('archive-grid',button.dataset.view==='grid'); }));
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
  const dots=gallery.querySelector('.gallery-dots');
  const dotButtons=slides.map((slide,i)=>{const b=document.createElement('button');b.type='button';b.setAttribute('aria-label',`Show project ${i+1}`);b.addEventListener('click',()=>show(i));dots.append(b);return b;});
  const show=index=>{
    active=(index+slides.length)%slides.length;
    slides.forEach((slide,i)=>{
      const current=i===active, before=slides.length>2&&i===(active-1+slides.length)%slides.length, after=slides.length>1&&i===(active+1)%slides.length;
      dotButtons[i].setAttribute('aria-current',current?'true':'false');slide.classList.toggle('is-active',current);slide.classList.toggle('is-prev',before);slide.classList.toggle('is-next',after);
      const art=slide.querySelector('button');art.setAttribute('aria-pressed',String(current));art.tabIndex=current||before||after?0:-1;
      slide.querySelector('.gallery-details').hidden=!current;
    });
    gallery.querySelector('.gallery-count').textContent=`${String(active+1).padStart(2,'0')} / ${String(slides.length).padStart(2,'0')}`;
  };
  slides.forEach((slide,i)=>slide.querySelector('button').addEventListener('click',()=>show(i)));
  prev.addEventListener('click',()=>show(active-1));next.addEventListener('click',()=>show(active+1));
  gallery.addEventListener('keydown',e=>{if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();show(active+(e.key==='ArrowRight'?1:-1));(e.key==='ArrowRight'?next:prev).focus();}});
  gallery.querySelectorAll('.gallery-details a').forEach(a=>a.addEventListener('click',()=>{const kind=document.querySelector('.archive-mode [data-kind="all"]');if(kind)kind.click();const all=document.querySelector('.filter[data-filter="all"]');if(all)all.click();const search=document.querySelector('#project-search');if(search){search.value='';search.dispatchEvent(new Event('input'));}}));
  let start=null;
  const track=gallery.querySelector('.gallery-track');
  track.addEventListener('touchstart',e=>{start=[e.changedTouches[0].clientX,e.changedTouches[0].clientY];},{passive:true});
  track.addEventListener('touchend',e=>{if(!start)return;const dx=e.changedTouches[0].clientX-start[0],dy=e.changedTouches[0].clientY-start[1];start=null;if(Math.abs(dx)>45&&Math.abs(dx)>Math.abs(dy)*1.3)show(active+(dx<0?1:-1));},{passive:true});
  track.addEventListener('touchcancel',()=>{start=null;});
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

// v3.5: progressive enhancement, native accessible dialogs and quick navigation.
(() => {
  const root=document.querySelector('.editorial-site');if(!root)return;
  root.classList.add('interactive-ready');
  document.querySelectorAll('.portfolio-dialog').forEach(dialog=>{
    dialog.querySelector('.dialog-close')?.addEventListener('click',()=>dialog.close());
    dialog.addEventListener('click',e=>{if(e.target===dialog){const r=dialog.getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)dialog.close();}});
  });
  const projectDialog=document.querySelector('#project-dialog');
  if(projectDialog?.showModal){
    const openProject=card=>{
      const body=projectDialog.querySelector('.project-dialog-body');body.replaceChildren();
      projectDialog.querySelector('h3').textContent=card.querySelector('h3').textContent;
      const art=card.querySelector('.project-art').cloneNode(true);body.append(art);
      ['.project-summary','.tags','.project-links'].forEach(selector=>{const node=card.querySelector(selector);if(node)body.append(node.cloneNode(true));});
      projectDialog.showModal();
    };
    document.querySelectorAll('.project-open').forEach(button=>{button.hidden=false;button.addEventListener('click',()=>openProject(button.closest('.project-card')));});
    document.querySelectorAll('.gallery-project-link').forEach(link=>link.addEventListener('click',e=>{const card=document.getElementById(link.hash.slice(1));if(card){e.preventDefault();openProject(card);}}));
  }
  const contactDialog=document.querySelector('#contact-dialog'),open=document.querySelector('.contact-open'),form=document.querySelector('.contact-form-slot form');
  if(contactDialog?.showModal&&open&&form){
    const slot=form.parentElement;
    // Keep the form inline if a submission returned field errors or a success notice.
    if(!form.querySelector('.form-error,.notice')){
      open.hidden=false;contactDialog.querySelector('.contact-dialog-body').append(form);
      open.addEventListener('click',()=>contactDialog.showModal());
    }
  }
  const photoDialog=document.querySelector('#photo-dialog');
  if(photoDialog?.showModal){
    document.querySelectorAll('img.zoom-photo').forEach(img=>{
      const button=document.createElement('button');button.type='button';button.className='photo-zoom-button';button.setAttribute('aria-label',`Enlarge ${img.alt}`);img.before(button);button.append(img);
      button.addEventListener('click',()=>{if(!img.naturalWidth)return;const target=photoDialog.querySelector('img');target.src=img.currentSrc||img.src;target.alt=img.alt;photoDialog.showModal();});
      const failed=()=>{button.hidden=true;};img.addEventListener('error',failed);if(img.complete&&!img.naturalWidth)failed();
    });
  }
  const print=document.querySelector('.print-resume');if(print){print.hidden=false;print.addEventListener('click',()=>window.print());}
  const back=document.querySelector('.back-top');if(back){back.addEventListener('click',e=>{e.preventDefault();window.scrollTo({top:0,behavior:matchMedia('(prefers-reduced-motion: reduce)').matches?'instant':'smooth'});});}
  const menu=document.querySelector('.menu-toggle');document.addEventListener('keydown',e=>{if(e.key==='Escape'&&menu?.getAttribute('aria-expanded')==='true'){menu.click();menu.focus();}});
})();

// v3.5.1: progressively enhance motion without hiding content if JS fails.
(() => {
  const site = document.querySelector('.editorial-site');
  if (!site) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        if (!reduced.matches) entry.target.classList.add('motion-revealed');
        observer.unobserve(entry.target);
      });
    }, {threshold: .15});
    site.querySelectorAll('.project-card, .capability-card, .training-row, .award-visuals figure, .about-current > div').forEach(el => {
      // Animate below-fold content only; initial page entrance handles visible content.
      if (el.getBoundingClientRect().top > innerHeight) observer.observe(el);
    });
  }
  const hero = site.querySelector('.editorial-hero'), portrait = hero?.querySelector('.home-portrait img');
  if (!hero || !portrait || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  const reset = () => { portrait.style.removeProperty('--folio-pointer-x'); portrait.style.removeProperty('--folio-pointer-y'); };
  hero.addEventListener('pointermove', e => {
    if (reduced.matches || e.pointerType !== 'mouse') return;
    const r = hero.getBoundingClientRect();
    portrait.style.setProperty('--folio-pointer-x', `${((e.clientX-r.left)/r.width-.5)*16}px`);
    portrait.style.setProperty('--folio-pointer-y', `${((e.clientY-r.top)/r.height-.5)*10}px`);
  }, {passive:true});
  hero.addEventListener('pointerleave', reset);
  reduced.addEventListener?.('change', reset);
})();
