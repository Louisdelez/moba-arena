// La page du compte : se connecter, créer un compte, mot de passe oublié, et le compte lui-même.
(() => {
  const en = document.documentElement.lang === 'en';
  const mots = en ? {
    faux: 'Wrong player name or password', confirme: 'Open the email you received to confirm your address, then sign in', pris: 'This player name or email address is already taken',
    pseudo: '3 to 16 unaccented letters, digits, _ or -', courriel: 'This email address is not valid', court: 'The password must be at least 8 characters', autre: 'Choose another password', pareil: 'The two passwords are not the same',
    ancien: 'The current password is wrong', change: 'Your password has been changed', trop: 'Too many attempts: wait a few minutes', suspendu: 'This account is suspended', panne: 'The account service is not responding: try again in a moment',
    parti: 'An email is on its way: its link lets you choose a new password', renvoye: 'A new email is on its way', vide: 'Fill in every field',
  } : {
    faux: 'Pseudo ou mot de passe incorrect', confirme: 'Ouvrez l’e-mail reçu pour confirmer votre adresse, puis connectez-vous', pris: 'Ce pseudo ou cette adresse e-mail est déjà pris',
    pseudo: '3 à 16 lettres sans accent, chiffres, _ ou -', courriel: 'Cette adresse e-mail n’est pas valable', court: 'Le mot de passe doit avoir au moins 8 caractères', autre: 'Choisissez un autre mot de passe', pareil: 'Les deux mots de passe ne sont pas les mêmes',
    ancien: 'Le mot de passe actuel est incorrect', change: 'Votre mot de passe est changé', trop: 'Trop d’essais : attendez quelques minutes', suspendu: 'Ce compte est suspendu', panne: 'Le service des comptes ne répond pas : réessayez dans un instant',
    parti: 'Un e-mail vient de partir : son lien permet de choisir un nouveau mot de passe', renvoye: 'Un nouvel e-mail vient de partir', vide: 'Remplissez tous les champs',
  };
  const S = window.Session;
  const vues = [...document.querySelectorAll('[data-vue]')];
  const vue = (n) => vues.find((v) => v.dataset.vue === n);
  const adresse = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  let attente = ''; // adresse à confirmer

  const dit = (f, texte, bien) => {
    const p = f.querySelector('.dit');
    p.textContent = texte;
    p.classList.toggle('bien', !!bien);
  };
  const montre = () => {
    const s = S.lit();
    const n = s ? 'moi' : { '#creer': 'creer', '#oubli': 'oubli' }[location.hash] || 'connexion';
    vues.forEach((v) => { v.hidden = v !== vue(n); });
    document.querySelector('.choix').hidden = !!s || n === 'oubli';
    for (const a of document.querySelectorAll('.choix a')) {
      if (a.hash === '#' + n) a.setAttribute('aria-current', 'page');
      else a.removeAttribute('aria-current');
    }
    if (s) {
      document.getElementById('mon-pseudo').textContent = s.pseudo;
      document.getElementById('mon-courriel').textContent = s.courriel;
    }
    document.querySelector('.renvoie').hidden = !attente;
  };
  addEventListener('hashchange', () => { document.querySelectorAll('.dit').forEach((p) => { p.textContent = ''; }); montre(); });
  addEventListener('storage', montre);

  // Ce que répond le service, en une phrase ; « ici » : les phrases propres à ce formulaire
  const phrase = (e, ici) => ici[e.code] || { 403: mots.suspendu, 429: mots.trop }[e.code] || mots.panne;

  const formulaire = (n, verifie, envoie, ici) => {
    const f = vue(n).matches('form') ? vue(n) : vue(n).querySelector('form');
    const bouton = f.querySelector('button.bouton');
    f.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      if (bouton.disabled) return;
      const v = Object.fromEntries([...new FormData(f)].map(([k, x]) => [k, k.startsWith('mdp') ? x : x.trim()]));
      const faute = Object.values(v).some((x) => !x) ? mots.vide : verifie(v);
      if (faute) return dit(f, faute);
      dit(f, '');
      bouton.disabled = true;
      try { await envoie(v, f); }
      catch (e) {
        if (e.code === 401 && /^Confirmez votre adresse/.test(e.message)) { attente = adresse.test(v.login || '') ? v.login : attente; dit(f, mots.confirme); montre(); }
        else dit(f, phrase(e, ici));
      }
      bouton.disabled = false;
    });
    return f;
  };

  const entre = formulaire('connexion', () => '', async (v, f) => {
    S.garde(await S.envoie('login', { login: v.login, password: v.mdp }));
    attente = '';
    f.reset();
    montre();
  }, { 400: mots.faux, 401: mots.faux });

  formulaire('creer', (v) => !/^[A-Za-z0-9_-]{3,16}$/.test(v.pseudo) ? mots.pseudo : !adresse.test(v.courriel) ? mots.courriel : v.mdp.length < 8 ? mots.court : v.mdp !== v.mdp2 ? mots.pareil : '', async (v, f) => {
    const r = await S.envoie('register', { username: v.pseudo, email: v.courriel, password: v.mdp });
    f.reset();
    if (r.verification_required) {
      attente = v.courriel;
      entre.elements.login.value = v.courriel;
      history.replaceState(null, '', '#connexion');
      montre();
      dit(entre, mots.confirme, true);
      return;
    }
    S.garde(r);
    montre();
  }, { 400: mots.autre, 409: mots.pris });

  formulaire('oubli', (v) => adresse.test(v.courriel) ? '' : mots.courriel, async (v, f) => {
    await S.envoie('recover', { email: v.courriel }).catch((e) => { if (e.code === 429 || !(e.code < 500)) throw e; });
    f.reset();
    dit(f, mots.parti, true);
  }, {});

  formulaire('moi', (v) => v.mdp1.length < 8 ? mots.court : v.mdp1 !== v.mdp2 ? mots.pareil : '', async (v, f) => {
    S.garde(await S.demande('password', { current_password: v.mdp, new_password: v.mdp1 }));
    f.reset();
    dit(f, mots.change, true);
  }, { 400: mots.autre, 401: mots.ancien });

  document.querySelector('.renvoie').addEventListener('click', async () => {
    try { await S.envoie('resend', { email: attente }); attente = ''; montre(); dit(entre, mots.renvoye, true); }
    catch (e) { dit(entre, phrase(e, {})); }
  });
  document.querySelector('.sortir').addEventListener('click', async () => {
    S.demande('logout').catch(() => {});
    S.oublie();
    document.querySelectorAll('.dit').forEach((p) => { p.textContent = ''; });
    history.replaceState(null, '', '#connexion');
    montre();
  });

  montre();
  // Le pseudo ou la session ont pu changer ailleurs
  if (S.lit()) S.demande('me').then((u) => { const s = S.lit(); if (s && u.username) { S.garde({ token: s.jeton, refresh_token: s.suite, expires_at: s.fin, user: u }); montre(); } }).catch(() => { if (!S.lit()) montre(); });
})();
