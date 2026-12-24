// La session du compte Epicube, partagée par toutes les pages : gardée dans ce navigateur, renouvelée quand elle va finir.
window.Session = (() => {
  const CLE = 'epicube';
  const lit = () => { try { return JSON.parse(localStorage.getItem(CLE)) || null; } catch { return null; } };
  const montre = () => {
    const s = lit();
    for (const a of document.querySelectorAll('.moi')) {
      a.dataset.vide ??= a.textContent;
      a.textContent = s ? s.pseudo : a.dataset.vide;
      a.classList.toggle('dedans', !!s);
    }
  };
  const oublie = () => { try { localStorage.removeItem(CLE); } catch {} montre(); };
  // Sans confirmation de l'adresse, le service ne donne pas encore de jeton
  const garde = (r) => {
    if (!r.token) return;
    const s = { jeton: r.token, suite: r.refresh_token, fin: r.expires_at, pseudo: r.user.username, courriel: r.user.email };
    try { localStorage.setItem(CLE, JSON.stringify(s)); } catch {}
    montre();
  };

  const envoie = async (chemin, corps, jeton) => {
    const entetes = {};
    if (corps) entetes['Content-Type'] = 'application/json';
    if (jeton) entetes.Authorization = 'Bearer ' + jeton;
    const r = await fetch('/api/auth/' + chemin, { method: chemin === 'me' ? 'GET' : 'POST', headers: entetes, body: corps && JSON.stringify(corps) });
    const v = await r.json().catch(() => ({}));
    if (!r.ok) throw Object.assign(new Error(v.error || ''), { code: r.status });
    return v;
  };

  // Un jeton de renouvellement ne sert qu'une fois : deux onglets ne doivent pas l'utiliser ensemble
  const renouvelle = (vieux) => {
    const fait = async () => {
      const s = lit();
      if (!s || s.jeton !== vieux) return;
      try { garde(await envoie('refresh', { refresh_token: s.suite })); }
      catch (e) { if (e.code >= 400 && e.code < 500 && e.code !== 429) oublie(); throw e; }
    };
    return navigator.locks ? navigator.locks.request('session-epicube', fait) : fait();
  };

  /** Une demande au nom du compte ouvert. */
  const demande = async (chemin, corps) => {
    let s = lit();
    if (s && s.fin && s.fin * 1000 < Date.now() + 60000) { await renouvelle(s.jeton); s = lit(); }
    if (!s) throw Object.assign(new Error(), { code: 401 });
    try { return await envoie(chemin, corps, s.jeton); }
    catch (e) {
      // Un 401 veut dire « session finie », sauf là où l'on vérifie un mot de passe
      if (e.code !== 401 || chemin === 'password') throw e;
      await renouvelle(s.jeton);
      s = lit();
      if (!s) throw e;
      return envoie(chemin, corps, s.jeton);
    }
  };

  document.addEventListener('DOMContentLoaded', montre);
  addEventListener('storage', (e) => { if (e.key === CLE) montre(); });
  return { lit, garde, oublie, envoie, demande };
})();
