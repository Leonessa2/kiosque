(() => {
  const b = [...document.querySelectorAll('.onglets button')]; if (!b.length) return;
  const z = document.querySelector('.couches'), g = [...z.querySelectorAll('g.k')], f = [...document.querySelectorAll('.fiche')];
  const aller = (i, foc) => { b.forEach((x, j) => { x.setAttribute('aria-selected', i === j); x.tabIndex = i === j ? 0 : -1; }); f.forEach((x, j) => x.hidden = i !== j); g.forEach(x => x.classList.toggle('on', +x.dataset.i === i)); z.classList.add('choix'); if (foc) b[i].focus(); };
  b.forEach((x, i) => { x.addEventListener('click', () => aller(i)); x.addEventListener('keydown', k => { const p = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[k.key]; if (p) { k.preventDefault(); aller((i + p + b.length) % b.length, true); } }); });
  g.forEach(x => x.addEventListener('click', () => aller(+x.dataset.i)));
})();
