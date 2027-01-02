(() => {
  const z = document.querySelector('.bandes'); if (!z) return;
  const D = JSON.parse(document.querySelector('#serie').textContent), cur = z.querySelector('.cur'), bu = z.querySelector('.bulle'), noms = Object.keys(D.s);
  let actif = noms[0];
  const f = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' });
  const montrer = x => {
    const s = D.s[actif], i = Math.max(0, Math.min(s.length - 1, Math.round(x * (s.length - 1)))), d = new Date(D.d + 'T00:00:00Z'); d.setUTCDate(d.getUTCDate() + i);
    const m = i >= 30 ? (s[i] / s[i - 30] - 1) * 100 : null, px = i / (s.length - 1) * 100;
    z.classList.add('on'); cur.style.left = `calc(${px}% - 1px)`; bu.innerHTML = `<b>${f.format(d)}</b><br>Index ${s[i].toFixed(1)}` + (m == null ? '' : `<br>${m < 0 ? '−' : '+'}${Math.abs(m).toFixed(1)}% over 30 days`);
    px > 60 ? (bu.style.right = `calc(${100 - px}% + .7rem)`, bu.style.left = 'auto') : (bu.style.left = `calc(${px}% + .7rem)`, bu.style.right = 'auto'); z._i = i;
  };
  z.addEventListener('pointermove', x => { const r = z.getBoundingClientRect(); montrer((x.clientX - r.left) / r.width); });
  z.addEventListener('pointerdown', x => { const r = z.getBoundingClientRect(); montrer((x.clientX - r.left) / r.width); });
  z.addEventListener('pointerleave', () => z.classList.remove('on')); z.addEventListener('blur', () => z.classList.remove('on'));
  z.addEventListener('keydown', x => { const n = D.s[actif].length - 1, i = z._i ?? n, p = { ArrowLeft: -1, ArrowRight: 1, PageUp: -30, PageDown: 30 }[x.key]; if (p) { x.preventDefault(); montrer((i + p) / n); } });
  document.querySelectorAll('.choix button').forEach(b => b.addEventListener('click', () => {
    actif = b.dataset.s; z.classList.remove('on');
    document.querySelectorAll('.choix button').forEach(o => o.setAttribute('aria-pressed', o === b));
    z.querySelectorAll('[data-g]').forEach(g => g.toggleAttribute('hidden', g.dataset.g !== actif));
  }));
})();
