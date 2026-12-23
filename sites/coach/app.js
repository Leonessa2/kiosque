(() => {
  const CLE = 'coach-v1'; let e = {}; try { e = JSON.parse(localStorage.getItem(CLE)) || {}; } catch (_) {}
  e.jours ||= {}; e.t ||= {}; const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(e)); } catch (_) {} };
  const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  // accueil
  const etat = () => { $$('.couloirs li').forEach(l => l.classList.toggle('fait', !!e.jours[l.dataset.j])); const n = Object.keys(e.jours).length, a = $('.avance'); if (a) { a.hidden = !n; a.querySelector('span').textContent = n === 7 ? 'All seven days done. You are ready.' : `${n} of 7 days done.`; } };
  etat(); $('#zero')?.addEventListener('click', () => { e.jours = {}; e.t = {}; garder(); etat(); });
  // taches
  $$('.taches input').forEach(i => { i.checked = !!e.t[i.id]; i.addEventListener('change', () => { i.checked ? e.t[i.id] = 1 : delete e.t[i.id]; garder(); }); });
  const f = $('#fini'); if (f) { const j = f.dataset.j, m = () => { f.textContent = e.jours[j] ? `Day ${j} done` : `Mark day ${j} as done`; f.setAttribute('aria-pressed', !!e.jours[j]); }; m(); f.addEventListener('click', () => { e.jours[j] ? delete e.jours[j] : e.jours[j] = 1; garder(); m(); }); }
  // heure locale et compte a rebours
  const h = $('#drop'); if (h) { const d = new Date(h.dataset.t), r = () => { const s = Math.floor((d - Date.now()) / 1e3), c = $('#rebours'); if (s <= 0) { c.textContent = 'It has started'; return; } const j = Math.floor(s / 86400), p = n => String(n).padStart(2, '0'); c.textContent = (j ? `${j} d ` : '') + `${p(Math.floor(s / 3600) % 24)}:${p(Math.floor(s / 60) % 60)}:${p(s % 60)}`; }; const fmt = (x, o) => new Intl.DateTimeFormat(undefined, o).format(x); h.textContent = fmt(d, { weekday: 'long', day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }) + ' (your time)'; const o = $('#ouvre'), z = $('#ferme'); if (o) { o.textContent = fmt(new Date(d - 432e5), { weekday: 'long', hour: '2-digit', minute: '2-digit' }); z.textContent = fmt(new Date(d - 3e5), { hour: '2-digit', minute: '2-digit' }); } r(); setInterval(r, 1000); }
  // exercice
  const x = $('.exo[data-q]'); if (!x) return;
  fetch(x.dataset.q).then(r => { if (!r.ok) throw 0; return r.json(); }).then(Q => {
    let n = 0; const bon = [];
    const el = (t, a, ...k) => { const z = Object.assign(document.createElement(t), a); z.append(...k); return z; };
    const poser = () => {
      const q = Q[n], b = q.r.map((r, i) => { const z = el('button', { type: 'button' }); if (r.i) z.append(el('img', { src: r.i, alt: '' })); z.append(r.t); z.addEventListener('click', () => juger(i)); return z; });
      const titre = el('h2', { textContent: q.q, tabIndex: -1 }), rep = el('div', { className: 'rep' + (q.r[0].i ? '' : ' mots') }, ...b), v = el('div', { className: 'verdict' }); v.setAttribute('role', 'status');
      const p = el('div', { className: 'points' }, ...Q.map((_, i) => el('i', { className: i === n ? 'ici' : i < n ? (bon[i] ? 'ok' : 'non') : '' }))); p.setAttribute('role', 'img'); p.setAttribute('aria-label', `Question ${n + 1} of ${Q.length}`);
      x.replaceChildren(p, titre, rep, v); if (n) titre.focus({ preventScroll: true });
      const juger = i => { if (bon[n] != null) return; bon[n] = i === q.b; b.forEach((z, j) => { z.disabled = true; if (j === q.b) z.classList.add('ok'); else if (j === i) z.classList.add('non'); }); v.append(el('b', {}, bon[n] ? 'Correct' : 'Not this one'), q.e); const s = el('button', { type: 'button', className: 'btn' }, n + 1 < Q.length ? 'Next question' : 'See my score'); s.addEventListener('click', () => { n++; n < Q.length ? poser() : fin(); }); x.append(s); s.focus({ preventScroll: true }); };
    };
    const fin = () => { const s = bon.filter(Boolean).length; const a = el('button', { type: 'button', className: 'btn' }, 'Do it again'); a.addEventListener('click', () => { n = 0; bon.length = 0; poser(); }); x.replaceChildren(el('div', { className: 'score' }, `${s}/${Q.length}`), el('p', {}, s === Q.length ? 'Perfect. New questions tomorrow.' : s > 3 ? 'Good eye. New questions tomorrow.' : 'Read the explanations once more, then try again. New questions tomorrow.'), a); };
    poser();
  }).catch(() => { x.textContent = 'The questions did not load. Check your connection and reload the page.'; });
})();
