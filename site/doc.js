// La documentation : une page à la fois, recherche, couleurs du code et bouton « Copier ».
(() => {
  const mots = document.documentElement.lang === 'en'
    ? { avant: 'Previous', apres: 'Next', rien: 'Nothing found.', copier: 'Copy', copie: 'Copied', choisi: 'Selected', deux: ': ' }
    : { avant: 'Précédent', apres: 'Suivant', rien: 'Rien pour ce mot.', copier: 'Copier', copie: 'Copié', choisi: 'Sélectionné', deux: ' : ' };
  const articles = [...document.querySelectorAll('article')];
  const liens = [...document.querySelectorAll('#plan a')];
  const suite = document.querySelector('.suite');
  const menu = document.querySelector('.deplie');
  const champ = document.getElementById('recherche');
  const resultats = document.getElementById('resultats');
  const plan = document.getElementById('plan');
  const titre = (a) => a.querySelector('h1').textContent;

  // ---------- Une page à la fois ----------
  const montre = () => {
    const but = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    const page = (but && but.closest('article')) || articles[0];
    const change = !page.classList.contains('actif');
    articles.forEach((a) => a.classList.toggle('actif', a === page));
    liens.forEach((l) => {
      if (l.hash === '#' + page.id) l.setAttribute('aria-current', 'page');
      else l.removeAttribute('aria-current');
    });
    document.title = titre(page) + ' · Moba Arena';
    menu.setAttribute('aria-expanded', 'false');

    const i = articles.indexOf(page);
    suite.replaceChildren(...[[articles[i - 1], mots.avant], [articles[i + 1], mots.apres]].filter(([a]) => a).map(([a, mot]) => {
      const l = document.createElement('a');
      const s = document.createElement('small');
      l.href = '#' + a.id;
      s.textContent = mot;
      l.append(s, titre(a));
      return l;
    }));
    if (i === 0 && suite.firstChild) suite.firstChild.style.marginLeft = 'auto';
    suite.hidden = false;

    if (but && but !== page && page.contains(but)) but.scrollIntoView({ behavior: 'instant' });
    else if (change) scrollTo({ top: 0, behavior: 'instant' });
  };
  addEventListener('hashchange', montre);
  montre();

  menu.addEventListener('click', () => menu.setAttribute('aria-expanded', menu.getAttribute('aria-expanded') !== 'true'));

  // ---------- Recherche ----------
  const simple = (s) => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/’/g, "'").toLowerCase();
  const index = [];
  for (const a of articles) {
    let section = '';
    for (const e of a.querySelectorAll('h1, h2, p, li, tr, pre')) {
      const t = (e.cells ? [...e.cells].map((x) => x.textContent.trim()).join(mots.deux) : e.textContent).replace(/\s+/g, ' ').trim();
      if (e.tagName === 'H2') section = t;
      if (t && !e.querySelector('.bouton')) index.push({ e, a, t, s: simple(t), ou: section ? titre(a) + ', ' + section.toLowerCase() : titre(a), poids: { H1: 0, H2: 1, TR: 2 }[e.tagName] ?? 3 });
    }
  }
  const extrait = (x, q) => {
    const k = x.s.indexOf(q);
    const de = Math.max(0, k - 30);
    const f = document.createDocumentFragment();
    const m = document.createElement('mark');
    m.textContent = x.t.slice(k, k + q.length);
    f.append((de ? '…' : '') + x.t.slice(de, k), m, x.t.slice(k + q.length, k + q.length + 60) + (x.t.length > k + q.length + 60 ? '…' : ''));
    return f;
  };
  const cherche = () => {
    const q = simple(champ.value.trim());
    const actif = q.length > 1;
    plan.hidden = actif;
    resultats.hidden = !actif;
    if (!actif) return;
    // Le mot exact d'abord : « soin » avant « force_des_soins »
    const mot = new RegExp('(^|[^a-z_])' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '($|[^a-z_])');
    const l = index.filter((x) => x.s.includes(q)).map((x) => ({ x, r: (mot.test(x.s) ? 0 : 10) + x.poids })).sort((a, b) => a.r - b.r).slice(0, 14);
    resultats.replaceChildren(...(l.length ? l : [null]).map((r) => {
      const li = document.createElement('li');
      if (!r) { li.textContent = mots.rien; return li; }
      const { x } = r;
      const lien = document.createElement('a');
      const b = document.createElement('b');
      lien.href = '#' + x.a.id;
      b.textContent = x.ou;
      lien.append(b, extrait(x, q));
      lien.addEventListener('click', (e) => {
        if (e.ctrlKey || e.metaKey || e.shiftKey) return;
        e.preventDefault();
        if (location.hash !== '#' + x.a.id) history.pushState(null, '', '#' + x.a.id);
        montre();
        x.e.scrollIntoView({ block: 'center', behavior: 'instant' });
        x.e.classList.remove('trouve');
        void x.e.offsetWidth;
        x.e.classList.add('trouve');
      });
      li.append(lien);
      return li;
    }));
  };
  champ.addEventListener('input', cherche);
  champ.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') resultats.querySelector('a')?.click();
    if (e.key === 'Escape') { champ.value = ''; cherche(); }
  });
  liens.forEach((l) => l.addEventListener('click', () => { if (l.hash === location.hash) menu.setAttribute('aria-expanded', 'false'); }));

  // ---------- Code ----------
  for (const code of document.querySelectorAll('pre code')) {
    const texte = code.textContent;
    if (code.classList.contains('json')) {
      const f = document.createDocumentFragment();
      let fin = 0;
      for (const m of texte.matchAll(/("(?:[^"\\]|\\.)*")(\s*:)?|-?\b\d+(?:\.\d+)?\b|\b(?:true|false)\b/g)) {
        const s = document.createElement('span');
        s.className = m[1] ? (m[2] ? 'c' : 't') : 'n';
        s.textContent = m[1] || m[0];
        f.append(texte.slice(fin, m.index), s);
        fin = m.index + s.textContent.length;
      }
      f.append(texte.slice(fin));
      code.replaceChildren(f);
    }
    const pre = code.parentElement;
    const bloc = document.createElement('div');
    const copie = document.createElement('button');
    bloc.className = 'bloc';
    copie.className = 'copie';
    copie.type = 'button';
    copie.textContent = mots.copier;
    copie.addEventListener('click', async () => {
      try {
        await navigator.clipboard.writeText(texte);
        copie.textContent = mots.copie;
      } catch {
        getSelection().selectAllChildren(code);
        copie.textContent = mots.choisi;
      }
      setTimeout(() => { copie.textContent = mots.copier; }, 1600);
    });
    pre.replaceWith(bloc);
    bloc.append(pre, copie);
  }
})();
