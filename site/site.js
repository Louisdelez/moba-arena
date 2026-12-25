// Menu, boutons de téléchargement, onglets et mouvements de la page d'accueil.
(() => {
  const en = document.documentElement.lang === 'en';
  const ici = document.currentScript.src;
  const calme = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------- Menu des petits écrans ----------
  const bouton = document.querySelector('.ouvre-menu');
  const bascule = (oui) => bouton.setAttribute('aria-expanded', oui);
  bouton.addEventListener('click', () => bascule(bouton.getAttribute('aria-expanded') !== 'true'));
  document.getElementById('navigation').addEventListener('click', () => bascule(false));
  addEventListener('keydown', (e) => { if (e.key === 'Escape') bascule(false); });

  // ---------- Téléchargements ----------
  const fichiers = window.TELECHARGEMENTS || {};
  for (const b of document.querySelectorAll('[data-fichier]')) {
    const f = fichiers[b.dataset.fichier] || {};
    if (f.lien) b.href = new URL(f.lien, ici);
    else {
      b.setAttribute('role', 'link');
      b.setAttribute('aria-disabled', 'true');
    }
    const taille = en ? (f.taille || '').replace(',', '.').replace('Go', 'GB').replace('Mo', 'MB') : f.taille;
    const mot = f.lien ? taille : en ? 'Coming soon' : 'Bientôt disponible';
    if (mot) b.append(Object.assign(document.createElement('small'), { textContent: mot }));
  }

  // ---------- Bande-annonce : rien ne se charge avant le clic, l'image revient à la fin ----------
  const film = document.querySelector('.film video');
  if (film) {
    const lire = document.querySelector('.lire');
    const attend = (oui) => { film.controls = !oui; lire.hidden = !oui; };
    lire.addEventListener('click', () => { attend(false); film.focus({ preventScroll: true }); film.play().catch(() => {}); });
    film.addEventListener('ended', () => {
      if (document.fullscreenElement) document.exitFullscreen();
      film.load();
      attend(true);
    });
    attend(true);
  }

  // ---------- Onglets : un rôle, un mode ----------
  for (const liste of document.querySelectorAll('[role=tablist]')) {
    const onglets = [...liste.children];
    const arc = liste.closest('section').querySelector('.arc');
    // Derrière les modes, la carte de celui qui est choisi. Les images se chargent quand la section approche : le clic les trouve prêtes.
    const terrain = liste.closest('section').querySelector('.terrain');
    const images = [];
    let devant = 0;
    const carte = (i) => images[i] ||= Object.assign(new Image(), { alt: '', onerror: () => { images[i] = null; }, src: new URL(`images/fond-${onglets[i].id.slice(2)}.webp`, ici) });
    const etale = async (i) => {
      if (i === devant) return;
      devant = i;
      const image = carte(i);
      try { await image.decode(); } catch { return; }
      if (i !== devant) return;
      terrain.append(image);
      image.animate({ opacity: [0, 1] }, calme ? 0 : 500).onfinish = () => { while (image.previousSibling) image.previousSibling.remove(); };
    };
    const choisit = (i, prend) => {
      onglets.forEach((o, j) => {
        o.setAttribute('aria-selected', i === j);
        o.tabIndex = i === j ? 0 : -1;
        document.getElementById(o.getAttribute('aria-controls')).classList.toggle('actif', i === j);
      });
      if (arc) arc.style.setProperty('--tour', i * 67 - 90 + 'deg');
      if (terrain) etale(i);
      if (prend) onglets[i].focus({ preventScroll: true });
    };
    onglets.forEach((o, i) => {
      o.addEventListener('click', () => choisit(i));
      o.addEventListener('keydown', (e) => {
        const n = onglets.length;
        const pas = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1 }[e.key];
        const vers = e.key === 'Home' ? 0 : e.key === 'End' ? n - 1 : pas && (i + pas + n) % n;
        if (vers === undefined) return;
        e.preventDefault();
        choisit(vers, true);
      });
    });
    choisit(0);
    liste.choisit = choisit;
    if (terrain) new IntersectionObserver(([x], vue) => {
      if (!x.isIntersecting) return;
      vue.disconnect();
      onglets.forEach((_, i) => carte(i));
    }, { rootMargin: '400px' }).observe(terrain);
  }

  // ---------- Changer de langue, sans perdre l'endroit ni ce qui est choisi ----------
  // Les deux versions ont les mêmes blocs dans le même ordre : on retient le numéro du bloc en haut de l'écran.
  const listes = [...document.querySelectorAll('[role=tablist]')];
  const blocs = () => [...document.querySelectorAll('main :is(section, h1, h2, p, li, tr, pre)')];
  const haut = (e) => e.getBoundingClientRect().top;
  for (const a of document.querySelectorAll('.langues a')) {
    a.addEventListener('click', () => {
      a.href = a.href.split('#')[0] + location.hash;
      const vus = blocs().map((e, i) => ({ e, i })).filter(({ e }) => e.getClientRects().length && haut(e) < 120);
      const bloc = scrollY > 40 && vus.length ? vus[vus.length - 1] : null;
      try {
        localStorage.setItem('langue', a.hreflang);
        sessionStorage.setItem('endroit', JSON.stringify({ i: bloc ? bloc.i : -1, y: bloc ? haut(bloc.e) : 0, choix: listes.map((l) => [...l.children].findIndex((o) => o.getAttribute('aria-selected') === 'true')) }));
      } catch {}
    });
  }
  try {
    const e = JSON.parse(sessionStorage.getItem('endroit'));
    sessionStorage.removeItem('endroit');
    if (e) {
      e.choix.forEach((n, k) => listes[k] && listes[k].choisit(n));
      if (e.i >= 0) addEventListener('load', () => setTimeout(() => {
        scrollTo({ top: haut(blocs()[e.i]) + scrollY - e.y, behavior: 'instant' });
      }));
    }
  } catch {}

  // ---------- Apparition au défilement ----------
  const voit = new IntersectionObserver((l) => {
    for (const x of l) if (x.isIntersecting) { x.target.classList.add('vu'); voit.unobserve(x.target); }
  }, { rootMargin: '0px 0px -12% 0px' });
  document.querySelectorAll('.entre').forEach((e) => voit.observe(e));

  // ---------- L'ouverture : profondeur sous la souris, braises qui montent ----------
  const scene = document.querySelector('.ouverture');
  if (!scene || calme) return;
  const toile = scene.querySelector('canvas');
  const c = toile.getContext('2d');
  const but = { x: 0, y: 0 };
  const la = { x: 0, y: 0 };
  let braises = [];
  let visible = false;
  let avant = 0;

  const nee = (partout) => ({
    x: Math.random(), y: partout ? Math.random() : 1.05, r: .9 + Math.random() * 2.3,
    v: .02 + Math.random() * .05, d: Math.random() * 6.3, or: Math.random() < .7,
  });
  const mesure = () => {
    const d = Math.min(devicePixelRatio || 1, 2);
    toile.width = scene.clientWidth * d;
    toile.height = scene.clientHeight * d;
    c.setTransform(d, 0, 0, d, 0, 0);
    braises = Array.from({ length: Math.min(110, Math.round(scene.clientWidth / 14)) }, () => nee(true));
  };
  const image = (t) => {
    if (!visible) return;
    const dt = Math.min((t - avant) / 1000, .05);
    avant = t;
    la.x += (but.x - la.x) * Math.min(1, dt * 4);
    la.y += (but.y - la.y) * Math.min(1, dt * 4);
    scene.style.setProperty('--x', la.x.toFixed(3));
    scene.style.setProperty('--y', la.y.toFixed(3));
    const l = scene.clientWidth;
    const h = scene.clientHeight;
    c.clearRect(0, 0, l, h);
    braises.forEach((b, i) => {
      b.y -= b.v * dt;
      b.d += dt;
      if (b.y < -.05) { braises[i] = nee(false); return; }
      const x = (b.x + Math.sin(b.d * .7) * .012) * l;
      c.globalAlpha = Math.min(1, b.y * 1.6) * (.45 + .4 * Math.sin(b.d * 2.3));
      c.fillStyle = c.shadowColor = b.or ? '#ffc56b' : '#a9d8ff';
      c.shadowBlur = 8;
      c.beginPath();
      c.arc(x, b.y * h, b.r, 0, 6.3);
      c.fill();
    });
    requestAnimationFrame(image);
  };
  new ResizeObserver(mesure).observe(scene);
  scene.addEventListener('pointermove', (e) => {
    if (e.pointerType !== 'mouse') return;
    but.x = e.clientX / innerWidth * 2 - 1;
    but.y = e.clientY / innerHeight * 2 - 1;
  });
  new IntersectionObserver(([x]) => {
    const oui = x.isIntersecting;
    if (oui && !visible) { avant = performance.now(); requestAnimationFrame(image); }
    visible = oui;
  }).observe(scene);
})();
