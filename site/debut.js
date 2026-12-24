// Chargé dans l'en-tête, avant l'affichage de la page.
document.documentElement.classList.add('js');
// Accueil, première visite : l'anglais si le navigateur n'est pas en français. Ensuite, la langue choisie.
(() => {
  const anglais = document.currentScript.dataset.anglais;
  if (!anglais) return;
  try {
    const l = localStorage.getItem('langue') || (navigator.language || 'fr').slice(0, 2);
    if (l !== 'fr' && !document.referrer.startsWith(location.origin + '/')) location.replace(anglais + location.hash);
  } catch {}
})();
