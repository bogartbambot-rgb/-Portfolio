(() => {
  const root = document.documentElement;
  let theme = 'dark';
  try { theme = localStorage.getItem('folio-theme') === 'light' ? 'light' : 'dark'; } catch (_) {}
  const apply = () => {
    root.dataset.theme = theme;
    document.querySelector('meta[name=theme-color]')?.setAttribute('content', theme === 'dark' ? '#111214' : '#dedfe1');
    document.querySelectorAll('.theme-toggle').forEach(b => {
      const nextTheme = theme === 'dark' ? 'light' : 'dark';
      b.setAttribute('aria-label', `Switch to ${nextTheme} mode`);
      b.setAttribute('title', `Switch to ${nextTheme} mode`);
      const icon = b.querySelector('.theme-toggle-icon');
      const label = b.querySelector('.theme-toggle-label');
      if (icon) icon.textContent = theme === 'dark' ? '☼' : '◐';
      if (label) label.textContent = theme === 'dark' ? 'Light mode' : 'Dark mode';
      if (!icon && !label) b.textContent = theme === 'dark' ? 'Light mode' : 'Dark mode';
    });
  };
  apply();
  // Eagerly load both registered portrait variants before capturing a theme frame.
  const portraitFrame = document.querySelector('.home-portrait');
  const darkPortrait = portraitFrame?.querySelector('.portrait-dark img');
  const lightPortrait = portraitFrame?.querySelector('.portrait-light img');
  const markUnavailable = () => portraitFrame?.classList.add('portrait-variant-unavailable');
  darkPortrait?.addEventListener('error', markUnavailable);
  if (darkPortrait?.complete && !darkPortrait.naturalWidth) markUnavailable();
  const waitForPortrait = async (next) => {
    const image = next === 'dark' ? darkPortrait : lightPortrait;
    if (!image || typeof image.decode !== 'function') return;
    try { await Promise.race([image.decode(), new Promise(resolve => setTimeout(resolve, 900))]); }
    catch (_) { if (next === 'dark') markUnavailable(); }
  };
  // Circular theme reveal: the new page is revealed from the toggle itself.
  // The fallback uses a small temporary color layer, never a duplicate page.
  let themeBusy = false;
  const reducedThemeMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const switchTheme = async (button) => {
    if (themeBusy) return;
    const next = theme === 'dark' ? 'light' : 'dark';
    const commit = () => {
      theme = next;
      try { localStorage.setItem('folio-theme', theme); } catch (_) {}
      apply();
    };
    if (reducedThemeMotion.matches || document.hidden || document.querySelector('dialog[open]')) {
      commit(); return;
    }
    themeBusy = true;
    await waitForPortrait(next);
    const rect = button.getBoundingClientRect();
    const x = Math.max(0, Math.min(innerWidth, rect.left + rect.width / 2));
    const y = Math.max(0, Math.min(innerHeight, rect.top + rect.height / 2));
    const radius = Math.ceil(Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y))) + 2;
    const start = `circle(0px at ${x}px ${y}px)`;
    const end = `circle(${radius}px at ${x}px ${y}px)`;
    const easing = 'cubic-bezier(.22,.61,.36,1)';
    let layer;
    try {
      if (typeof document.startViewTransition === 'function' && CSS.supports('clip-path', start)) {
        root.style.setProperty('--theme-reveal-start', start);
        root.style.setProperty('--theme-reveal-end', end);
        root.classList.add('theme-revealing');
        const transition = document.startViewTransition(commit);
        // A skipped transition still runs its update callback; consume ready rejection.
        transition.ready.catch(() => {});
        await transition.finished;
      } else if (typeof Element.prototype.animate === 'function' && CSS.supports('clip-path', start)) {
        layer = document.createElement('div');
        layer.className = `theme-reveal-fallback to-${next}`;
        layer.setAttribute('aria-hidden', 'true');
        // The legacy color overlay also contains the next outfit at the exact
        // viewport coordinates of the original. The circle clips both together.
        const current = portraitFrame?.querySelector(theme === 'dark' && !portraitFrame.classList.contains('portrait-variant-unavailable') ? '.portrait-dark img' : '.portrait-light img');
        const target = next === 'dark' && !portraitFrame?.classList.contains('portrait-variant-unavailable') ? darkPortrait : lightPortrait;
        if (current && target?.complete && target.naturalWidth) {
          const r = current.getBoundingClientRect();
          if (r.bottom > 0 && r.top < innerHeight && r.width > 0) {
            const clone = document.createElement('img');
            clone.src = target.currentSrc || target.src;
            clone.alt = '';
            clone.className = 'theme-reveal-portrait';
            const cs = getComputedStyle(current);
            Object.assign(clone.style, {left:`${r.left}px`,top:`${r.top}px`,width:`${r.width}px`,height:`${r.height}px`,objectFit:cs.objectFit,objectPosition:cs.objectPosition,maskImage:cs.maskImage,filter:cs.filter});
            layer.append(clone);
          }
        }
        document.body.append(layer);
        await layer.animate([{clipPath:start}, {clipPath:end}], {duration:480,easing,fill:'forwards'}).finished;
        commit();
        await layer.animate([{opacity:1},{opacity:0}], {duration:160,fill:'forwards'}).finished;
      } else {
        commit();
      }
    } catch (_) {
      // A browser can skip or cancel a transition. Always leave the requested theme active.
      commit();
    } finally {
      layer?.remove();
      root.classList.remove('theme-revealing');
      root.style.removeProperty('--theme-reveal-start');
      root.style.removeProperty('--theme-reveal-end');
      themeBusy = false;
    }
  };
  document.querySelectorAll('.theme-toggle').forEach(b => b.addEventListener('click', () => switchTheme(b)));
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

// Mobile outline: vector contours, independent of Android text-stroke/font shaping.
// Generated from Arimo Bold outlines (SIL OFL 1.1); no font file or runtime dependency.
(() => {
  const container = document.querySelector('.hero-name-outline');
  const text = container?.querySelector('span')?.textContent.trim().toUpperCase();
  if (!text) return;
  const glyphs = {"A":[1479,"M1133 0 1008 360H471L346 0H51L565 1409H913L1425 0ZM942 582 803 987 739 1192Q723 1134 709.0 1088.0Q695 1042 537 582Z"],"B":[1479,"M1386 402Q1386 210 1242.0 105.0Q1098 0 842 0H137V1409H782Q1040 1409 1172.5 1319.5Q1305 1230 1305 1055Q1305 935 1238.5 852.5Q1172 770 1036 741Q1207 721 1296.5 633.5Q1386 546 1386 402ZM1090 425Q1090 623 806 623H432V219H817Q959 219 1024.5 270.5Q1090 322 1090 425ZM1008 1015Q1008 1110 947.5 1150.0Q887 1190 768 1190H432V841H770Q895 841 951.5 884.5Q1008 928 1008 1015Z"],"C":[1479,"M795 212Q1062 212 1166 480L1423 383Q1340 179 1179.5 79.5Q1019 -20 795 -20Q455 -20 269.5 172.5Q84 365 84 711Q84 1058 263.0 1244.0Q442 1430 782 1430Q1030 1430 1186.0 1330.5Q1342 1231 1405 1038L1145 967Q1112 1073 1015.5 1135.5Q919 1198 788 1198Q588 1198 484.5 1074.0Q381 950 381 711Q381 468 487.5 340.0Q594 212 795 212Z"],"D":[1479,"M1393 715Q1393 497 1307.5 334.5Q1222 172 1065.5 86.0Q909 0 707 0H137V1409H647Q1003 1409 1198.0 1229.5Q1393 1050 1393 715ZM1096 715Q1096 942 978.0 1061.5Q860 1181 641 1181H432V228H682Q872 228 984.0 359.0Q1096 490 1096 715Z"],"E":[1366,"M137 0V1409H1245V1181H432V827H1184V599H432V228H1286V0Z"],"F":[1251,"M432 1181V745H1153V517H432V0H137V1409H1176V1181Z"],"G":[1593,"M806 211Q921 211 1029.0 244.5Q1137 278 1196 330V525H852V743H1466V225Q1354 110 1174.5 45.0Q995 -20 798 -20Q454 -20 269.0 170.5Q84 361 84 711Q84 1059 270.0 1244.5Q456 1430 805 1430Q1301 1430 1436 1063L1164 981Q1120 1088 1026.0 1143.0Q932 1198 805 1198Q597 1198 489.0 1072.0Q381 946 381 711Q381 472 492.5 341.5Q604 211 806 211Z"],"H":[1479,"M1046 0V604H432V0H137V1409H432V848H1046V1409H1341V0Z"],"I":[569,"M137 0V1409H432V0Z"],"J":[1139,"M524 -20Q305 -20 187.5 75.0Q70 170 31 382L324 425Q342 316 391.0 263.5Q440 211 526 211Q614 211 659.5 270.0Q705 329 705 439V1178H424V1409H999V446Q999 226 874.0 103.0Q749 -20 524 -20Z"],"K":[1479,"M1112 0 606 647 432 514V0H137V1409H432V770L1067 1409H1411L809 813L1460 0Z"],"L":[1251,"M137 0V1409H432V228H1188V0Z"],"M":[1706,"M1307 0V854Q1307 883 1307.5 912.0Q1308 941 1317 1161Q1246 892 1212 786L958 0H748L494 786L387 1161Q399 929 399 854V0H137V1409H532L784 621L854 356L917 582L1176 1409H1569V0Z"],"N":[1479,"M995 0 381 1085Q399 927 399 831V0H137V1409H474L1097 315Q1079 466 1079 590V1409H1341V0Z"],"O":[1593,"M1507 711Q1507 491 1420.0 324.0Q1333 157 1171.0 68.5Q1009 -20 793 -20Q461 -20 272.5 175.5Q84 371 84 711Q84 1050 272.0 1240.0Q460 1430 795.0 1430.0Q1130 1430 1318.5 1238.0Q1507 1046 1507 711ZM1206 711Q1206 939 1098.0 1068.5Q990 1198 795 1198Q597 1198 489.0 1069.5Q381 941 381 711Q381 479 491.5 345.5Q602 212 793 212Q991 212 1098.5 342.0Q1206 472 1206 711Z"],"P":[1366,"M1296 963Q1296 827 1234.0 720.0Q1172 613 1056.5 554.5Q941 496 782 496H432V0H137V1409H770Q1023 1409 1159.5 1292.5Q1296 1176 1296 963ZM999 958Q999 1180 737 1180H432V723H745Q867 723 933.0 783.5Q999 844 999 958Z"],"Q":[1593,"M1507 711Q1507 429 1368.5 241.5Q1230 54 983 4Q1017 -95 1078.5 -139.0Q1140 -183 1251 -183Q1310 -183 1370 -173L1368 -375Q1242 -403 1126 -403Q963 -403 856.0 -312.0Q749 -221 684 -10Q399 17 241.5 207.5Q84 398 84 711Q84 1050 272.0 1240.0Q460 1430 795.0 1430.0Q1130 1430 1318.5 1238.0Q1507 1046 1507 711ZM1206 711Q1206 939 1098.0 1068.5Q990 1198 795 1198Q597 1198 489.0 1069.5Q381 941 381 711Q381 479 491.0 345.0Q601 211 793 211Q991 211 1098.5 341.0Q1206 471 1206 711Z"],"R":[1479,"M1105 0 778 535H432V0H137V1409H841Q1093 1409 1230.0 1300.5Q1367 1192 1367 989Q1367 841 1283.0 733.5Q1199 626 1056 592L1437 0ZM1070 977Q1070 1180 810 1180H432V764H818Q942 764 1006.0 820.0Q1070 876 1070 977Z"],"S":[1366,"M1286 406Q1286 199 1132.5 89.5Q979 -20 682 -20Q411 -20 257.0 76.0Q103 172 59 367L344 414Q373 302 457.0 251.5Q541 201 690 201Q999 201 999 389Q999 449 963.5 488.0Q928 527 863.5 553.0Q799 579 616 616Q458 653 396.0 675.5Q334 698 284.0 728.5Q234 759 199.0 802.0Q164 845 144.5 903.0Q125 961 125 1036Q125 1227 268.5 1328.5Q412 1430 686 1430Q948 1430 1079.5 1348.0Q1211 1266 1249 1077L963 1038Q941 1129 873.5 1175.0Q806 1221 680 1221Q412 1221 412 1053Q412 998 440.5 963.0Q469 928 525.0 903.0Q581 878 752 842Q955 799 1042.5 762.5Q1130 726 1181.0 677.5Q1232 629 1259.0 561.5Q1286 494 1286 406Z"],"T":[1251,"M773 1181V0H478V1181H23V1409H1229V1181Z"],"U":[1479,"M723 -20Q432 -20 277.5 122.0Q123 264 123 528V1409H418V551Q418 384 497.5 297.5Q577 211 731 211Q889 211 974.0 301.5Q1059 392 1059 561V1409H1354V543Q1354 275 1188.5 127.5Q1023 -20 723 -20Z"],"V":[1366,"M834 0H535L14 1409H322L612 504Q640 415 686 238L709 325Q739 445 758 504L1047 1409H1352Z"],"W":[1933,"M1567 0H1217L1026 815Q991 959 967 1116Q943 985 928.0 916.5Q913 848 715 0H365L2 1409H301L505 499L551 279Q579 418 605.5 544.5Q632 671 805 1409H1135L1313 659Q1334 575 1384 279L1409 395L1462 625L1632 1409H1931Z"],"X":[1366,"M1038 0 684 561 330 0H18L506 741L59 1409H371L684 911L997 1409H1307L879 741L1348 0Z"],"Y":[1366,"M831 578V0H537V578L35 1409H344L682 813L1024 1409H1333Z"],"Z":[1251,"M1192 0H61V209L823 1178H137V1409H1151V1204L389 231H1192Z"],"0":[1139,"M1055 705Q1055 348 932.5 164.0Q810 -20 565 -20Q81 -20 81 705Q81 958 134.0 1118.0Q187 1278 293.0 1354.0Q399 1430 573 1430Q823 1430 939.0 1249.0Q1055 1068 1055 705ZM773 705Q773 900 754.0 1008.0Q735 1116 693.0 1163.0Q651 1210 571 1210Q486 1210 442.5 1162.5Q399 1115 380.5 1007.5Q362 900 362 705Q362 512 381.5 403.5Q401 295 443.5 248.0Q486 201 567 201Q647 201 690.5 250.5Q734 300 753.5 409.0Q773 518 773 705Z"],"1":[1139,"M129 0V209H478V1170L140 959V1180L493 1409H759V209H1082V0Z"],"2":[1139,"M71 0V195Q126 316 227.5 431.0Q329 546 483 671Q631 791 690.5 869.0Q750 947 750 1022Q750 1206 565 1206Q475 1206 427.5 1157.5Q380 1109 366 1012L83 1028Q107 1224 229.5 1327.0Q352 1430 563 1430Q791 1430 913.0 1326.0Q1035 1222 1035 1034Q1035 935 996.0 855.0Q957 775 896.0 707.5Q835 640 760.5 581.0Q686 522 616.0 466.0Q546 410 488.5 353.0Q431 296 403 231H1057V0Z"],"3":[1139,"M1065 391Q1065 193 935.0 85.0Q805 -23 565 -23Q338 -23 204.0 81.5Q70 186 47 383L333 408Q360 205 564 205Q665 205 721.0 255.0Q777 305 777 408Q777 502 709.0 552.0Q641 602 507 602H409V829H501Q622 829 683.0 878.5Q744 928 744 1020Q744 1107 695.5 1156.5Q647 1206 554 1206Q467 1206 413.5 1158.0Q360 1110 352 1022L71 1042Q93 1224 222.0 1327.0Q351 1430 559 1430Q780 1430 904.5 1330.5Q1029 1231 1029 1055Q1029 923 951.5 838.0Q874 753 728 725V721Q890 702 977.5 614.5Q1065 527 1065 391Z"],"4":[1139,"M940 287V0H672V287H31V498L626 1409H940V496H1128V287ZM672 957Q672 1011 675.5 1074.0Q679 1137 681 1155Q655 1099 587 993L260 496H672Z"],"5":[1139,"M1082 469Q1082 245 942.5 112.5Q803 -20 560 -20Q348 -20 220.5 75.5Q93 171 63 352L344 375Q366 285 422.0 244.0Q478 203 563 203Q668 203 730.5 270.0Q793 337 793 463Q793 574 734.0 640.5Q675 707 569 707Q452 707 378 616H104L153 1409H1000V1200H408L385 844Q487 934 640 934Q841 934 961.5 809.0Q1082 684 1082 469Z"],"6":[1139,"M1065 461Q1065 236 939.0 108.0Q813 -20 591 -20Q342 -20 208.5 154.5Q75 329 75 672Q75 1049 210.5 1239.5Q346 1430 598 1430Q777 1430 880.5 1351.0Q984 1272 1027 1106L762 1069Q724 1208 592 1208Q479 1208 414.5 1095.0Q350 982 350 752Q395 827 475.0 867.0Q555 907 656 907Q845 907 955.0 787.0Q1065 667 1065 461ZM783 453Q783 573 727.5 636.5Q672 700 575 700Q482 700 426.0 640.5Q370 581 370 483Q370 360 428.5 279.5Q487 199 582.0 199.0Q677 199 730.0 266.5Q783 334 783 453Z"],"7":[1139,"M1049 1186Q954 1036 869.5 895.0Q785 754 722.0 611.5Q659 469 622.5 318.5Q586 168 586 0H293Q293 176 339.0 340.5Q385 505 472.0 675.5Q559 846 788 1178H88V1409H1049Z"],"8":[1139,"M1076 397Q1076 199 945.0 89.5Q814 -20 571 -20Q330 -20 197.5 89.0Q65 198 65 395Q65 530 143.0 622.5Q221 715 352 737V741Q238 766 168.0 854.0Q98 942 98 1057Q98 1230 220.5 1330.0Q343 1430 567 1430Q796 1430 918.5 1332.5Q1041 1235 1041 1055Q1041 940 971.5 853.0Q902 766 785 743V739Q921 717 998.5 627.5Q1076 538 1076 397ZM785 420Q785 641 565 641Q463 641 408.5 583.0Q354 525 354 416Q354 292 408.0 235.0Q462 178 573 178Q682 178 733.5 235.0Q785 292 785 420ZM752 1040Q752 1140 706.0 1186.5Q660 1233 567 1233Q385 1233 385 1040Q385 838 569 838Q661 838 706.5 885.0Q752 932 752 1040Z"],"9":[1139,"M1063 727Q1063 352 926.0 166.0Q789 -20 537 -20Q351 -20 245.5 59.5Q140 139 96 311L360 348Q399 201 540 201Q658 201 721.5 314.0Q785 427 787 649Q749 574 662.5 531.5Q576 489 476 489Q290 489 180.5 615.5Q71 742 71 958Q71 1180 199.5 1305.0Q328 1430 563 1430Q816 1430 939.5 1254.5Q1063 1079 1063 727ZM766 924Q766 1055 708.5 1132.5Q651 1210 556 1210Q463 1210 409.5 1142.5Q356 1075 356 956Q356 839 409.0 768.5Q462 698 557 698Q647 698 706.5 759.5Q766 821 766 924Z"]," ":[569,""],"-":[682,"M80 409V653H600V409Z"],"'":[487,"M354 898H135L109 1409H381Z"]};
  if ([...text].some(ch => !Object.prototype.hasOwnProperty.call(glyphs,ch))) return; // preserve editable names in other scripts
  const ns = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(ns,'svg');
  svg.setAttribute('class','mobile-name-vector');
  svg.setAttribute('aria-hidden','true');
  svg.setAttribute('focusable','false');
  let x = 80;
  for (const ch of text) {
    const [advance, d] = glyphs[ch];
    if (d) {
      const path = document.createElementNS(ns,'path');
      path.setAttribute('d',d);
      path.setAttribute('transform',`translate(${x} 1650) scale(1 -1)`);
      svg.append(path);
    }
    x += advance + 65;
  }
  const width = x + 80;
  svg.setAttribute('viewBox',`0 0 ${width} 2130`);
  svg.setAttribute('width',`${width/2048}em`);
  svg.setAttribute('height',`${2130/2048}em`);
  container.append(svg);
  container.classList.add('mobile-vector-ready');
})();

(() => {
  const button=document.querySelector('.motion-toggle'), name=document.querySelector('.hero-name-outline');
  if(!button||!name)return;
  button.addEventListener('click',()=>{
    const paused=name.classList.toggle('motion-paused');
    name.closest('.editorial-site').classList.toggle('effects-paused',paused);
    document.dispatchEvent(new Event('folio-motion-change'));
    button.setAttribute('aria-pressed',String(paused));
    button.setAttribute('aria-label',paused?'Resume motion effects':'Pause motion effects');
    button.title=paused?'Resume motion effects':'Pause motion effects';button.textContent=paused?'▶':'Ⅱ';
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
    root.append(projectDialog); // Keep dialogs outside animated sections.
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
    // Keep the form inline if a submission returned field errors or a success notice.
    if(!form.querySelector('.form-error,.notice')){
      // Move the native dialog outside animated content; keep the same form and CSRF token.
      root.append(contactDialog);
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
  if (!site.classList.contains('one-page') && 'IntersectionObserver' in window) {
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
  const hero = site.querySelector('.editorial-hero'), portrait = hero?.querySelector('.home-portrait');
  if (!hero || !portrait || !matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  const reset = () => { portrait.style.removeProperty('--folio-pointer-x'); portrait.style.removeProperty('--folio-pointer-y'); };
  hero.addEventListener('pointermove', e => {
    if (reduced.matches || e.pointerType !== 'mouse' || document.documentElement.classList.contains('theme-revealing')) return;
    const r = hero.getBoundingClientRect();
    portrait.style.setProperty('--folio-pointer-x', `${((e.clientX-r.left)/r.width-.5)*16}px`);
    portrait.style.setProperty('--folio-pointer-y', `${((e.clientY-r.top)/r.height-.5)*10}px`);
  }, {passive:true});
  hero.addEventListener('pointerleave', reset);
  reduced.addEventListener?.('change', reset);
})();

// v3.6 — two-second launch, adaptive particles and magnetic controls.
(() => {
  const site = document.querySelector('.editorial-site');
  if (!site) return;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const fine = matchMedia('(hover: hover) and (pointer: fine)');
  const paused = () => reduced.matches || site.classList.contains('effects-paused');
  const loader = site.querySelector('.folio-loader');
  let seen = false;
  try { seen = sessionStorage.getItem('folio-intro-36') === '1'; } catch (_) {}
  const reload = performance.getEntriesByType('navigation')[0]?.type === 'reload';
  if (loader && !reduced.matches && (!seen || reload)) {
    try { sessionStorage.setItem('folio-intro-36', '1'); } catch (_) {}
    loader.hidden = false;
    site.classList.add('is-intro-loading');
    const start = performance.now();
    let timer = 0, frame = 0, finished = false;
    const finish = () => {
      if (finished) return;
      finished = true; clearTimeout(timer); cancelAnimationFrame(frame);
      loader.hidden = true; site.classList.remove('is-intro-loading');
      document.removeEventListener('keydown', skip);
      document.removeEventListener('focusin', finish);
      reduced.removeEventListener?.('change', motionChanged);
    };
    const skip = e => { if (e.key === 'Escape' || e.key === 'Tab') finish(); };
    const motionChanged = () => { if (reduced.matches) finish(); };
    const tick = now => {
      if (finished) return;
      const elapsed = now - start;
      loader.querySelector('.loader-percent').textContent = `${String(Math.min(100,Math.floor(elapsed/20))).padStart(2,'0')}%`;
      if (elapsed >= 1750) loader.classList.add('is-leaving');
      if (elapsed >= 2000) finish(); else frame = requestAnimationFrame(tick);
    };
    timer = setTimeout(finish, 2000); // fallback even when rAF is throttled
    frame = requestAnimationFrame(tick);
    document.addEventListener('keydown', skip);
    document.addEventListener('focusin', finish);
    reduced.addEventListener?.('change', motionChanged);
  }

  const canvas = site.querySelector('.particle-field');
  const ctx = canvas?.getContext('2d');
  let pointer = null, w = 0, h = 0, dots = [], frame = 0, previous = 0;
  const resize = () => {
    if (!ctx) return;
    w = innerWidth; h = innerHeight;
    const ratio = Math.min(devicePixelRatio || 1, 1.75);
    canvas.width = Math.round(w*ratio); canvas.height = Math.round(h*ratio);
    ctx.setTransform(ratio,0,0,ratio,0,0);
    const count = Math.max(18,Math.min(fine.matches?76:36,Math.round(w*h/18000)));
    dots = Array.from({length:count},()=>({x:Math.random()*w,y:Math.random()*h,r:.7+Math.random()*1.1,vx:(Math.random()-.5)*23,vy:(Math.random()-.5)*19,a:.24+Math.random()*.37}));
  };
  const render = now => {
    frame = 0;
    if (!ctx || paused() || document.hidden) return;
    if (now-previous >= 30) {
      const dt = Math.min((now-previous)/1000,.065); previous = now;
      ctx.clearRect(0,0,w,h);
      const light = document.documentElement.dataset.theme === 'light';
      for (const d of dots) {
        d.x += d.vx*dt; d.y += d.vy*dt;
        if (pointer && fine.matches) {
          const dx=d.x-pointer.x,dy=d.y-pointer.y,dist=Math.hypot(dx,dy);
          if(dist>1 && dist<105){const force=(1-dist/105)*65*dt;d.x+=dx/dist*force;d.y+=dy/dist*force;}
        }
        if(d.x<-4)d.x=w+4;else if(d.x>w+4)d.x=-4;
        if(d.y<-4)d.y=h+4;else if(d.y>h+4)d.y=-4;
        ctx.beginPath();ctx.arc(d.x,d.y,d.r * (light ? 1.18 : 1),0,Math.PI*2);
        ctx.fillStyle=light?`rgba(30,35,44,${Math.min(.83,d.a*1.35+.09)})`:`rgba(215,222,235,${d.a})`;ctx.fill();
      }
    }
    frame=requestAnimationFrame(render);
  };
  const sync = () => {
    if (frame) cancelAnimationFrame(frame); frame=0;
    if (ctx && !paused() && !document.hidden) { previous=performance.now(); frame=requestAnimationFrame(render); }
    if (paused()) ctx?.clearRect(0,0,w,h);
  };
  resize(); sync();
  window.addEventListener('resize',resize,{passive:true});
  document.addEventListener('visibilitychange',sync);
  document.addEventListener('folio-motion-change',sync);
  reduced.addEventListener?.('change',sync);
  fine.addEventListener?.('change',()=>{resize();sync();});
  document.addEventListener('pointermove',e=>{
    if(e.pointerType!=='mouse'||!fine.matches||paused()||site.classList.contains('is-intro-loading'))return;
    pointer={x:e.clientX,y:e.clientY};
  },{passive:true});
  document.documentElement.addEventListener('pointerleave',()=>{pointer=null;});
  const targets=site.querySelectorAll('.icon-button,.brand-mark,.nav-contact,.hero-side-note a,.motion-toggle,.actions .button,.quick-contact a,.gallery-controls button,.skill-tile,.contact-symbol,.dialog-close');
  for(const el of targets){
    el.classList.add('magnetic-target');let x=0,y=0;
    const reset=()=>{x=y=0;el.style.removeProperty('--magnetic-x');el.style.removeProperty('--magnetic-y');};
    el.addEventListener('pointermove',e=>{
      if(e.pointerType!=='mouse'||!fine.matches||paused())return;
      const r=el.getBoundingClientRect();
      x=Math.max(-8,Math.min(8,(e.clientX-(r.left+r.width/2-x))*.23));
      y=Math.max(-8,Math.min(8,(e.clientY-(r.top+r.height/2-y))*.23));
      el.style.setProperty('--magnetic-x',`${x}px`);el.style.setProperty('--magnetic-y',`${y}px`);
    },{passive:true});
    el.addEventListener('pointerleave',reset);el.addEventListener('blur',reset);
    document.addEventListener('folio-motion-change',reset);reduced.addEventListener?.('change',reset);
  }
})();

// v3.7.5 — restore whole-section fade in/out with the original soft blur.
(() => {
  const site = document.querySelector('.one-page');
  if (!site || !('IntersectionObserver' in window)) return;
  const targets = site.querySelectorAll('.editorial-hero, .landing-strip, .public-main > .section');
  // A viewport-relative active band also works for sections taller than the screen.
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      entry.target.classList.toggle('section-visible', entry.isIntersecting);
    }
  }, {threshold:0, rootMargin:'-8% 0px -12% 0px'});
  targets.forEach(el => observer.observe(el));
  site.classList.add('section-motion-ready');
  // The CSS handles keyboard focus, pause, reduced motion and printing.
})();

// v3.7.1 — keep the navigation highlight synchronized with the visible section.
// Ordinary fragment links remain usable with JavaScript disabled.
(() => {
  const site = document.querySelector('.one-page');
  if (!site) return;
  const header = site.querySelector('.editorial-header');
  const links = Array.from(header.querySelectorAll('a[data-section]'));
  const sections = links.map(link => document.getElementById(link.dataset.section)).filter(Boolean);
  if (!sections.length) return;
  let frame = 0;
  const update = () => {
    frame = 0;
    const line = header.getBoundingClientRect().bottom + 56;
    let current = sections[0];
    for (const section of sections) {
      if (section.getBoundingClientRect().top <= line) current = section;
    }
    if (scrollY > 0 && Math.ceil(scrollY + innerHeight) >= document.documentElement.scrollHeight - 3) current = sections[sections.length - 1];
    for (const link of links) {
      const active = link.dataset.section === current.id;
      link.classList.toggle('current', active);
      if (active) link.setAttribute('aria-current','location');
      else link.removeAttribute('aria-current');
    }
  };
  const schedule = () => { if (!frame) frame = requestAnimationFrame(update); };
  window.addEventListener('scroll', schedule, {passive:true});
  window.addEventListener('resize', schedule, {passive:true});
  window.addEventListener('hashchange', schedule);
  window.addEventListener('load', schedule, {once:true});
  if ('ResizeObserver' in window) new ResizeObserver(schedule).observe(site.querySelector('main'));
  schedule();
})();
