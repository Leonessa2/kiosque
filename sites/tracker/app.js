(() => {
  const $ = s => document.querySelector(s), RAR = ['Common', 'Uncommon', 'Rare', 'Ultra Rare', 'Secret Rare', 'Artist Proof'];
  const CLE = 'collection-v1', V = document.body.dataset.v;
  let col = {}, index = null, fiches = {}, neuf = null;
  try { col = JSON.parse(localStorage.getItem(CLE)) || {}; } catch (_) {}
  const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(col)); } catch (_) {} };
  const arg = v => v == null ? 'no floor' : '$' + (v >= 1000 ? Math.round(v).toLocaleString('en-US') : Number.isInteger(+v.toFixed(2)) ? v.toFixed(0) : v.toFixed(2));
  const dire = t => { const d = $('.dit'); d.textContent = t; d.classList.add('la'); clearTimeout(dire.t); dire.t = setTimeout(() => d.classList.remove('la'), 3200); };
  const el = (n, a = {}, ...k) => { const x = document.createElement(n); for (const c in a) c === 'on' ? Object.entries(a.on).forEach(([t, f]) => x.addEventListener(t, f)) : a[c] != null && (c in x && c !== 'list' ? x[c] = a[c] : x.setAttribute(c, a[c])); x.append(...k.filter(y => y != null)); return x; };

  const charger = () => index ||= fetch('/d/index.json?v=' + V).then(r => { if (!r.ok) throw 0; return r.json(); }).then(l => l.map(g => ({ n: g[0], s: g[0].normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase() + ' ' + g[1].toLowerCase(), l: g[1], p: g[2] }))).catch(x => { index = null; throw x; });
  const lot = c => fiches[c] ||= fetch(`/d/${c}.json?v=${V}`).then(r => { if (!r.ok) throw 0; return r.json(); }).catch(x => { delete fiches[c]; throw x; });

  const inp = $('#q'), liste = $('#res');
  let attente;
  const chercher = async () => {
    const t = inp.value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
    if (t.length < 2) { liste.hidden = true; return; }
    let idx;
    try { idx = await charger(); } catch (_) { liste.replaceChildren(el('li', { className: 'vide' }, 'The catalogue did not load. Check your connection and type again.')); liste.hidden = false; return; }
    const mots = t.split(/\s+/), r = idx.filter(g => mots.every(m => g.s.includes(m)));
    r.sort((a, b) => b.s.startsWith(t) - a.s.startsWith(t) || a.n.length - b.n.length);
    liste.replaceChildren(...(r.length ? r.slice(0, 25).map(g => el('li', {}, el('div', {}, g.n), el('div', { className: 'choix' }, ...g.p.map(p => el('button', { type: 'button', on: { click: () => ajouter(p[0], g.n) } }, RAR[p[1]], el('b', {}, arg(p[2]))))))) : [el('li', { className: 'vide' }, 'Nothing in the catalogue matches that. Try one word of the name, or the brand.')]));
    liste.hidden = false; liste.scrollTop = 0;
  };
  inp.addEventListener('input', () => { clearTimeout(attente); attente = setTimeout(chercher, 120); });
  inp.addEventListener('focus', () => { charger().catch(() => {}); if (inp.value.length > 1) chercher(); });
  document.addEventListener('click', x => { if (!x.target.closest('.cherche')) liste.hidden = true; });
  document.addEventListener('keydown', x => {
    if (x.key === 'Escape') { liste.hidden = true; inp.focus(); }
    if ((x.key === 'ArrowDown' || x.key === 'ArrowUp') && !liste.hidden && x.target.closest('.cherche')) {
      const b = [...liste.querySelectorAll('button')], i = b.indexOf(document.activeElement); x.preventDefault();
      const j = i + (x.key === 'ArrowDown' ? 1 : -1); j < 0 ? inp.focus() : b[Math.min(j, b.length - 1)]?.focus();
    }
  });

  function ajouter(k, nom) { col[k] ? col[k].q++ : col[k] = { q: 1 }; neuf = k; garder(); dessiner(); dire(`${nom} added`); }
  async function dessiner() {
    const cles = Object.keys(col), zone = $('#pieces');
    $('#vide').hidden = cles.length > 0; $('#outils').hidden = zone.hidden = $('#bilan').hidden = !cles.length;
    if (!cles.length) { $('#somme').textContent = '$0'; $('#sous').textContent = 'at floor price'; return; }
    let f;
    try { const lots = [...new Set(cles.map(c => c.slice(0, 2)))]; f = Object.assign({}, ...await Promise.all(lots.map(lot))); }
    catch (_) { dire('Prices did not load. Your collection is safe: reload the page.'); return; }
    let total = 0, paye = 0, valPayee = 0, sans = 0, nb = 0;
    const li = cles.filter(k => f[k]).map(k => {
      const [nom, rar, floor, img, lic, tir, lien] = f[k], c = col[k], v = floor == null ? null : floor * c.q;
      nb += c.q; v == null ? sans++ : total += v; if (c.p != null && v != null) { paye += c.p * c.q; valPayee += v; }
      const ec = c.p != null && v != null ? v - c.p * c.q : null;
      return { v: v ?? -1, n: el('li', { className: k === neuf ? 'neuf' : '' },
        img ? el('img', { src: img, alt: '', loading: 'lazy', width: 66, height: 83, on: { error: x => x.target.replaceWith(el('span', { className: 'vign' })) } }) : el('span', { className: 'vign' }),
        el('div', {}, el('strong', {}, el('a', { href: lien, rel: 'noopener' }, nom)), el('span', { className: 'det' }, [RAR[rar], lic, tir ? tir.toLocaleString('en-US') + ' made' : null].filter(Boolean).join(' · '))),
        el('label', { className: 'q' }, 'Copies', el('input', { type: 'number', min: 1, max: 9999, value: c.q, inputMode: 'numeric', on: { change: x => { c.q = Math.max(1, Math.min(9999, Math.round(+x.target.value) || 1)); garder(); dessiner(); } } })),
        el('label', { className: 'paye' }, 'Paid each, $', el('input', { type: 'number', min: 0, step: '0.01', value: c.p ?? '', placeholder: '–', inputMode: 'decimal', on: { change: x => { x.target.value === '' ? delete c.p : c.p = Math.max(0, +x.target.value); garder(); dessiner(); } } })),
        el('div', { className: 'val' }, el('span', { className: 'etq' + (v == null ? ' rien' : '') }, arg(v)), ec == null ? null : el('small', { className: ec < 0 ? 'b' : 'h' }, (ec < 0 ? '−' : '+') + arg(Math.abs(ec)))),
        el('button', { className: 'oter', type: 'button', ariaLabel: `Remove ${nom}`, innerHTML: '<svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M3 3l12 12M15 3L3 15" stroke="currentColor" stroke-width="2.4"/></svg>', on: { click: () => { delete col[k]; garder(); dessiner(); dire(`${nom} removed`); } } })) };
    });
    li.sort((a, b) => b.v - a.v); zone.replaceChildren(...li.map(x => x.n)); neuf = null;
    $('#somme').textContent = arg(total);
    $('#sous').textContent = `${nb.toLocaleString('en-US')} ${nb > 1 ? 'pieces' : 'piece'}, at floor price`;
    const d = valPayee - paye;
    $('#bilan').replaceChildren(...[paye ? el('span', {}, 'Paid ', el('b', {}, arg(paye))) : null, paye ? el('span', {}, 'Difference today ', el('b', { className: d < 0 ? 'b' : 'h' }, (d < 0 ? '−' : '+') + arg(Math.abs(d)))) : null, sans ? el('span', {}, `${sans} without a floor price, not counted`) : null].filter(Boolean));
  }

  const code = () => Object.entries(col).map(([k, c]) => k + '.' + c.q + (c.p != null ? '.' + Math.round(c.p * 100) : '')).join(',');
  const lire = t => { const o = {}; for (const m of t.split(',')) { const [k, q, p] = m.split('.'); if (/^[0-9a-f]{10}$/.test(k)) o[k] = { q: Math.max(1, Math.min(9999, +q || 1)), ...(p ? { p: p / 100 } : {}) }; } return o; };
  $('#lien').addEventListener('click', async () => { const u = location.origin + '/#c=' + code(); try { await navigator.clipboard.writeText(u); dire('Link copied. Open it on your other device.'); } catch (_) { prompt('Copy this link:', u); } });
  $('#csv').addEventListener('click', async () => {
    const f = Object.assign({}, ...await Promise.all([...new Set(Object.keys(col).map(c => c.slice(0, 2)))].map(lot))), g = s => '"' + String(s ?? '').replace(/"/g, '""') + '"';
    const t = ['Name,Rarity,Licensor,Copies,Paid each USD,Floor USD,Value USD', ...Object.entries(col).filter(([k]) => f[k]).map(([k, c]) => [g(f[k][0]), RAR[f[k][1]], g(f[k][4]), c.q, c.p ?? '', f[k][2] ?? '', f[k][2] == null ? '' : (f[k][2] * c.q).toFixed(2)].join(','))].join('\r\n');
    const a = el('a', { href: URL.createObjectURL(new Blob(['\ufeff' + t], { type: 'text/csv' })), download: 'veve-collection.csv' }); a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5e3);
  });
  $('#tout').addEventListener('click', () => { if (confirm('Remove every piece from this collection?')) { col = {}; garder(); dessiner(); } });
  $('#exemple').addEventListener('click', x => { x.currentTarget.dataset.k.split(',').forEach(k => col[k] ||= { q: 1 }); garder(); dessiner(); dire('Three pieces added. Remove them when you like.'); });

  const h = location.hash.match(/^#(c|add)=(.+)$/);
  if (h) {
    const o = lire(h[2]), n = Object.keys(o).length;
    if (n && (h[1] === 'add' || !Object.keys(col).length || confirm(`Replace the collection on this device with the ${n} pieces in this link?`))) { col = h[1] === 'add' ? { ...o, ...col } : o; garder(); dire(`${n} ${n > 1 ? 'pieces' : 'piece'} loaded`); }
    history.replaceState(null, '', '/');
  }
  dessiner();
})();
