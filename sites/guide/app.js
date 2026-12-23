(() => {
  const m = document.querySelector('.machine'); if (!m) return;
  const ec = m.querySelector('.ecran'), vue = ec.querySelector('.vue'), cases = [...m.querySelectorAll('.case')], sel = m.querySelector('select'), vide = m.querySelector('.rien');
  const t = (n, c, x) => { const e = document.createElement(n); if (c) e.className = c; e.textContent = x; return e; };
  const choisir = (b, montrer) => {
    cases.forEach(c => c.setAttribute('aria-pressed', c === b)); if (!b) return;
    const d = b.dataset, dl = document.createElement('dl');
    [['Slot', b.querySelector('i').textContent], ['Rarity', d.r], ['Edition size', d.t], ['Store price', d.s], ['Released', d.d], ['Licensor', d.l]].forEach(([k, v]) => v && dl.append(t('dt', '', k), t('dd', '', v)));
    const a = t('a', 'btn', 'See it on VeVe'); a.href = d.u; a.rel = 'noopener';
    vue.replaceChildren(t('strong', '', d.n), t('div', 'gros', d.p), dl, a); if (montrer) ec.classList.add('plein');
  };
  cases.forEach(b => b.addEventListener('click', () => choisir(b, true)));
  m.querySelector('.fermer').addEventListener('click', () => { ec.classList.remove('plein'); m.querySelector('.case[aria-pressed=true]')?.focus(); });
  document.addEventListener('keydown', x => { if (x.key === 'Escape') ec.classList.remove('plein'); });
  sel?.addEventListener('change', () => { let n = 0; cases.forEach(b => { const v = !sel.value || b.dataset.l === sel.value; b.parentNode.hidden = !v; n += v; }); vide.hidden = n > 0; ec.classList.remove('plein'); choisir(cases.find(b => !b.parentNode.hidden)); });
  choisir(cases[0]);
})();
