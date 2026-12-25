(() => {
  const c = document.querySelector('.conv');
  if (c) {
    const usd = +c.dataset.usd, eur = +c.dataset.eur || 0, i = Object.fromEntries([...c.querySelectorAll('input')].map(x => [x.name, x])), t = { omi: usd, usd: 1, eur: eur };
    const lire = s => parseFloat(s.replace(/[\s\u202f\u00a0]/g, '').replace(',', '.')), ecr = (n, d) => n.toLocaleString('fr-FR', { maximumFractionDigits: d });
    const calc = de => { const v = lire(i[de].value); for (const k in i) if (k !== de) { const x = v * t[de] / t[k]; i[k].value = isFinite(x) ? ecr(x, k === 'omi' ? 0 : x < 1 ? 4 : 2) : ''; } };
    for (const k in i) { i[k].addEventListener('input', () => calc(k)); i[k].addEventListener('focus', () => i[k].select()); i[k].addEventListener('blur', () => { const v = lire(i[k].value); if (isFinite(v)) i[k].value = ecr(v, k === 'omi' ? 0 : v < 1 ? 4 : 2); }); }
    calc('omi');
  }
  const g = document.querySelector('.graf');
  if (g) {
    const D = JSON.parse(document.querySelector('#serie').textContent), cur = g.querySelector('.cur'), b = g.querySelector('.bulle'); let n = D.length - 1;
    const m = x => { n = Math.max(0, Math.min(D.length - 1, Math.round(x * (D.length - 1)))); const p = n / (D.length - 1) * 100, [j, v] = D[n]; g.classList.add('on'); cur.style.left = `calc(${p}% - 1px)`; b.textContent = new Intl.DateTimeFormat('fr-FR', { day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC' }).format(new Date(j)) + ' : ' + (v * 1000).toLocaleString('fr-FR', { minimumFractionDigits: 3, maximumFractionDigits: 3 }) + ' $'; p > 55 ? (b.style.right = `calc(${100 - p}% + .5rem)`, b.style.left = 'auto') : (b.style.left = `calc(${p}% + .5rem)`, b.style.right = 'auto'); };
    const e = x => { const r = g.getBoundingClientRect(); m((x.clientX - r.left) / r.width); };
    g.addEventListener('pointermove', e); g.addEventListener('pointerdown', e); g.addEventListener('pointerleave', () => g.classList.remove('on')); g.addEventListener('blur', () => g.classList.remove('on'));
    g.addEventListener('keydown', x => { const p = { ArrowLeft: -1, ArrowRight: 1 }[x.key]; if (p) { x.preventDefault(); m((n + p) / (D.length - 1)); } });
  }
})();
