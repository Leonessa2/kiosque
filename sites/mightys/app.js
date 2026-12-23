(() => {
  const CLE = 'mightys-v1'; let a = new Set(); try { a = new Set(JSON.parse(localStorage.getItem(CLE)) || []); } catch (_) {}
  const garder = () => { try { localStorage.setItem(CLE, JSON.stringify([...a])); } catch (_) {} };
  const cartes = [...document.querySelectorAll('.carte[data-c]')], argent = v => '$' + Math.round(v).toLocaleString('en-US');
  const out = document.querySelector('.outils output'), S = document.querySelector('#serie'), M = document.querySelector('#montrer'), T = document.querySelector('#tri'), jeu = document.querySelector('.outils ~ * .jeu'), rien = document.querySelector('.rien');
  const peindre = () => {
    cartes.forEach(c => { const o = a.has(c.dataset.c), b = c.querySelector('.haric'); c.classList.toggle('a-moi', o); b.setAttribute('aria-pressed', o); b.textContent = o ? 'Mine' : 'I have it'; });
    if (!out) return;
    const l = [...(jeu || document.querySelector('.table9')).querySelectorAll('.carte[data-c]')], n = l.filter(c => a.has(c.dataset.c)).length, m = l.filter(c => !a.has(c.dataset.c) && +c.dataset.p), s = m.reduce((x, c) => x + +c.dataset.p, 0);
    out.innerHTML = `${n} of ${l.length}<small>${n === l.length ? 'Complete. Shout it from the roof.' : `The missing ones cost ${argent(s)} at floor price`}</small>`;
    if (jeu) { let v = 0; l.forEach(c => { const o = a.has(c.dataset.c), ok = (!S.value || c.dataset.s === S.value) && (M.value === 'tout' || (M.value === 'moi') === o); c.parentNode.hidden = !ok; v += ok; }); rien.hidden = v > 0; }
  };
  document.addEventListener('click', e => { const b = e.target.closest('.haric'); if (!b) return; const c = b.closest('.carte').dataset.c; a.has(c) ? a.delete(c) : a.add(c); garder(); peindre(); });
  S?.addEventListener('change', peindre); M?.addEventListener('change', peindre);
  T?.addEventListener('change', () => { const k = { no: c => +c.dataset.n, bas: c => +c.dataset.p || 1e9, haut: c => -(+c.dataset.p || 0), rare: c => +c.dataset.t || 1e9 }[T.value]; [...jeu.children].sort((x, y) => k(x.firstElementChild) - k(y.firstElementChild)).forEach(x => jeu.append(x)); });
  peindre();
  const z = document.querySelector('.graf .z');
  if (z) {
    const D = JSON.parse(document.querySelector('#hist').textContent), t0 = Date.parse(D.a), t1 = Date.parse(D.b), J = 864e5, cur = z.querySelector('.cur'), b = z.querySelector('.bulle'), f = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', year: 'numeric', timeZone: 'UTC' }); let x = 1;
    const m = p => { x = Math.max(0, Math.min(1, p)); const j = Math.round(x * (t1 - t0) / J); let v = null; for (const [d, w] of D.p) { if (d > j) break; v = w; } z.classList.add('on'); cur.style.left = `calc(${x * 100}% - 1px)`; b.textContent = f.format(new Date(t0 + j * J)) + ': ' + (v == null ? 'no price' : '$' + (v % 1 ? v.toFixed(2) : v.toLocaleString('en-US'))); x > .55 ? (b.style.right = `calc(${100 - x * 100}% + .5rem)`, b.style.left = 'auto') : (b.style.left = `calc(${x * 100}% + .5rem)`, b.style.right = 'auto'); };
    const e = q => { const r = z.getBoundingClientRect(); m((q.clientX - r.left) / r.width); };
    z.addEventListener('pointermove', e); z.addEventListener('pointerdown', e); z.addEventListener('pointerleave', () => z.classList.remove('on')); z.addEventListener('blur', () => z.classList.remove('on')); z.addEventListener('keydown', q => { const p = { ArrowLeft: -.01, ArrowRight: .01 }[q.key]; if (p) { q.preventDefault(); m(x + p); } });
  }
})();
