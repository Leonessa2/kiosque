"use strict";
(() => {
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)];
// --- le feu
function feu(c) {
const fo = (v) => { const i = c.parentNode.querySelector(".f"); if (i) i.style.opacity = v; };
const g=c.getContext&&c.getContext("2d");if(!g)return;
const mq=matchMedia("(prefers-reduced-motion: reduce)"),W=1400,H=790,E=[];
const sp=document.createElement("canvas");sp.width=sp.height=32;const x=sp.getContext("2d"),r=x.createRadialGradient(16,16,0,16,16,16);r.addColorStop(0,"rgba(255,214,130,1)");r.addColorStop(.35,"rgba(255,130,30,.6)");r.addColorStop(1,"rgba(255,80,10,0)");x.fillStyle=r;x.fillRect(0,0,32,32);
const br=(e,y)=>{e.x=600+Math.random()*820;e.y=y||690+Math.random()*100;e.v=26+Math.random()*64;e.r=1+Math.random()*2.4;e.s=Math.random()*6;e.a=0;e.d=3+Math.random()*5;return e;};
for(let i=0;i<54;i++){const e=br({},150+Math.random()*640);e.a=Math.random()*e.d;E.push(e);}
const im=new Image();let ok=false,id=0,last=0,vis=true;
const F=(n,a)=>{g.globalAlpha=a;g.drawImage(im,(n%4)*700,Math.floor(n/4)*516,700,516,750,310,650,480);};
const draw=(t)=>{id=0;const dt=Math.min(.05,(t-last)/1000||0);last=t;
g.globalCompositeOperation="source-over";g.globalAlpha=1;g.clearRect(0,0,W,H);
if(ok){const f=t/72,n=Math.floor(f)%16,q=f-Math.floor(f);F(n,1);F((n+1)%16,q);}
g.globalCompositeOperation="lighter";
for(const e of E){e.a+=dt;e.y-=e.v*dt;if(e.a>e.d)br(e);const q=e.a/e.d,s=e.r*4.5;g.globalAlpha=Math.max(0,Math.sin(Math.PI*q)*(.6+.4*Math.sin(e.a*13+e.s)));g.drawImage(sp,e.x+Math.sin(e.s+e.a*1.6)*14-s/2,e.y-s/2,s,s);}
go();};
const go=()=>{if(!id&&vis&&!mq.matches)id=requestAnimationFrame(draw);};
const ch=()=>{if(mq.matches){cancelAnimationFrame(id);id=0;g.clearRect(0,0,W,H);fo(1);}else{if(ok)fo(0);go();}};mq.addEventListener("change",ch);
im.onload=()=>{ok=true;if(!mq.matches)fo(0);};im.src=c.dataset.feu;
const io=new IntersectionObserver((r)=>{vis=r[r.length-1].isIntersecting;if(!vis){cancelAnimationFrame(id);id=0;}else go();});io.observe(c);
go();
}
$$("canvas[data-feu]").forEach(feu);

// --- lecture des releves : un morceau du fichier par objet
const garde = {};
async function releve(pos, len, n) {
  if (garde[pos]) return garde[pos];
  const r = await fetch("/d/mints-20260716.bin?v=1", { headers: { Range: `bytes=${pos}-${pos + len - 1}` } });
  if (!r.ok) throw new Error(r.status);
  let b = await r.arrayBuffer();
  if (r.status === 200 && b.byteLength > len) b = b.slice(pos, pos + len);
  const t = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  return (garde[pos] = { h: t.subarray(0, n), v: t.subarray(n, 2 * n), m: t.subarray(2 * n, 3 * n) });
}
const taille = (t, max) => (t.length > 5 ? 20.2 : t.length > 4 ? 24.6 : t.length < 3 ? 37 : t.length < 4 ? 34 : 30.36) * (max || 1);
const grand = (el, t) => { el.innerHTML = ""; for (let k = 12; k; k--) { const s = document.createElement("span"); s.style.transform = `scale(${1 - k * 0.0085})`; s.textContent = t; el.append(s); } for (const b of ["i", "b"]) { const x = document.createElement(b); x.textContent = t; el.append(x); } };

// --- accueil : le numero tape s'affiche derriere la voiture
const p = $("input[data-o]");
if (p) {
  const o = JSON.parse(p.dataset.o), [sens, mots] = JSON.parse(p.dataset.w), champs = $$("input[data-in]"), num = $("[data-num]"), pin = $("[data-pin]");
  let jeton = 0;
  const montrer = async (txt, d) => {
    const v = /^\d+$/.test(txt) ? +txt : 0, ok = v >= 1 && v <= o[3], t = ok ? String(v) : "?", moi = ++jeton;
    champs.forEach((c) => { if (c !== d) c.value = txt; });
    num.style.fontSize = taille(t) + "cqw"; $$("[data-n]", num).forEach((x) => (x.textContent = t));
    const dire = (a, b) => { $$("[data-r1]").forEach((x) => (x.textContent = a)); $$("[data-r2]").forEach((x) => (x.textContent = b)); };
    if (!ok) return dire(mots[10], mots[11]);
    if (pin) { const i = v - 1; pin.style.left = ((i % 250) * 10 + 5) / 25 + "%"; pin.style.top = (Math.floor(i / 250) * 10 + 5) / 5 + "%"; }
    try { const r = await releve(o[4], o[5], o[3]); if (moi !== jeton) return; const h = r.h[v - 1]; dire(h === 255 ? mots[13] : mots[Math.min(9, Math.max(0, h - 1))], sens[v] || mots[12]); }
    catch (_) { dire("…", sens[v] || mots[12]); }
  };
  champs.forEach((c) => c.addEventListener("input", () => { c.value = c.value.replace(/\D/g, "").slice(0, 5); montrer(c.value, c); }));
  $$("[data-go]").forEach((b) => b.addEventListener("click", () => montrer(b.dataset.go)));
}

// --- chercher un mint
const f = $("#f");
if (f) {
  const fr = f.dataset.l === "fr", L = (a, b) => (fr ? b : a), CF = "https://d11unjture0ske.cloudfront.net/", q = $("#q"), m = $("#m"), ls = $("#ls"), no = $("#no"), sc = $(".mt");
  const N = (n) => n.toLocaleString(fr ? "fr-FR" : "en-US"), RAR = fr ? ["Commune", "Peu commune", "Rare", "Ultra rare", "Secrète", "Épreuve d’artiste"] : ["Common", "Uncommon", "Rare", "Ultra Rare", "Secret Rare", "Artist Proof"];
  const mois = (k) => new Date(Date.UTC(2021, k - 1, 1)).toLocaleDateString(fr ? "fr-FR" : "en-US", { month: "long", year: "numeric", timeZone: "UTC" });
  const TEINTES = [["#ff7a1f", "#3d0f1c", "#0b0407"], ["#ff4fa0", "#3a1470", "#0d0a35"], ["#ff3b4e", "#4c0713", "#12030a"], ["#5a8aff", "#101c70", "#040516"], ["#3fd6a0", "#0a4334", "#02140f"], ["#f0bc1c", "#2b2a35", "#07090d"], ["#b88cff", "#2a1e66", "#070618"], ["#5af0ff", "#0b4a68", "#04121f"]];
  let O = [], mq = [], W = null, cur = null, jeton = 0;
  const plat = (t) => t.normalize("NFKD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
  const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
  const item = (o) => { const li = el("li"), b = el("button"); b.type = "button"; const i = el("img"); if (o[12]) i.src = CF + o[12]; i.alt = ""; i.loading = "lazy"; const s = el("span", "", o[1]); s.append(el("small", "", `${RAR[o[2]] || ""}, ${N(o[3])} mint${o[3] > 1 ? "s" : ""}`)); b.append(i, s); b.addEventListener("click", () => choisir(o)); li.append(b); return li; };
  const fermer = () => { ls.hidden = true; q.setAttribute("aria-expanded", "false"); };
  const chercher = () => {
    const t = plat(q.value).split(/\s+/).filter(Boolean); ls.innerHTML = "";
    const r = []; for (const o of O) { const n = (o.p = o.p || plat(o[1] + " " + (mq[o[15]] || "") + " " + (RAR[o[2]] || ""))); if (t.every((x) => n.includes(x))) r.push(o); if (r.length === 40) break; }
    if (!r.length) ls.append(el("li", "", L("Nothing by that name.", "Rien à ce nom."))); else r.forEach((o) => ls.append(item(o)));
    ls.hidden = false; q.setAttribute("aria-expanded", "true");
  };
  const choisir = (o) => { cur = o; q.value = o[1]; fermer(); const v = +m.value; if (!(v >= 1 && v <= o[3])) m.value = o[3] >= 88 ? "88" : "1"; montrer(); m.focus(); };
  const motifs = (n, max, o) => {
    const t = String(n), r = [], a = (x) => r.includes(x) || r.push(x);
    if (n === 1) a(L("The first of the run", "Le premier du tirage")); if (n === max) a(L("The last of the run", "Le dernier du tirage"));
    for (const i of o[16]) if (W.a[i][0] === n) a(W.a[i][1]);
    if (W.g[n]) a(W.g[n]);
    if (t.length > 1 && /^(\d)\1+$/.test(t)) a(L("One digit repeated", "Un seul chiffre répété"));
    else if (t.length > 2 && t === [...t].reverse().join("")) a(L("Reads the same both ways", "Se lit dans les deux sens"));
    if (t.length > 2 && ("0123456789".includes(t) || "9876543210".includes(t))) a(L("Digits in a row", "Des chiffres qui se suivent"));
    if (n >= 100 && n % (t.length > 3 ? 1000 : 100) === 0) a(L("A round number", "Un nombre rond"));
    const d = o[14].split("-").map(Number); if (n === d[1] * 100 + d[2] || n === d[2] * 100 + d[1]) a(L("Its drop day, written as a number", "Le jour de son drop, écrit en chiffres"));
    if (n === d[0]) a(L("The year it was released", "L’année de sa sortie"));
    const c = o[1].match(/#(\d+)/), y = o[1].match(/\((19\d\d|20\d\d)\)/); if (c && +c[1] === n) a(L("The issue number of this comic", "Le numéro de ce comic")); if (y && +y[1] === n && n !== d[0]) a(L("The year this series began", "L’année où cette série commence"));
    if (n > 1 && n < 10) a(L("A single digit", "Un seul chiffre"));
    return r;
  };
  const rempli = (ul, l) => { ul.innerHTML = ""; for (const [b, t, go] of l) { const li = el("li"); li.append(el("b", "", b)); if (go) { const x = el("button", "", t); x.type = "button"; x.style.cssText = "all:unset;cursor:pointer;text-decoration:underline"; x.tabIndex = 0; x.addEventListener("click", () => { m.value = go; montrer(); }); li.append(x); } else li.append(el("span", "", t)); ul.append(li); } };
  async function montrer() {
    if (!cur) return; const o = cur, n = +m.value, moi = ++jeton, ok = n >= 1 && n <= o[3], t = ok ? String(n) : "?";
    const c = TEINTES[o[0] === "c898af60" ? 0 : (o[15] * 7 + 1) % TEINTES.length]; ["--a", "--b", "--c"].forEach((k, i) => sc.style.setProperty(k, c[i]));
    const nu = $("#nu"); nu.style.setProperty("--fs", taille(t, 1.75) + "cqw"); grand(nu, t); const ob = $("#ob"); if (ob.dataset.i !== o[0]) { ob.dataset.i = o[0]; if (o[12]) ob.src = CF + o[12]; ob.alt = o[1]; ob.hidden = !o[12]; }
    if (!ok) { no.textContent = L(`This item has ${N(o[3])} mints.`, `Cet objet a ${N(o[3])} mints.`); return; }
    history.replaceState(null, "", `#${o[0]}/${n}`); no.textContent = "";
    let r; try { r = await releve(o[4], o[5], o[3]); } catch (_) { no.textContent = L("The records did not load. Try again.", "Les relevés n’ont pas chargé. Réessaie."); return; }
    if (moi !== jeton) return;
    const h = r.h[n - 1], v = r.v[n - 1], k = r.m[n - 1], dl = $("#fa"); dl.innerHTML = "";
    const fait = (a, b) => { const d = el("div"); d.append(el("dt", "", a), el("dd", "", b)); dl.append(d); };
    fait("Mint", `${n} / ${N(o[3])}`);
    fait(L("Status", "Statut"), h === 0 ? L("Not on record", "Aucune trace") : h === 1 ? L("Never released", "Jamais sorti") : h === 255 ? L("Retired", "Retiré") : L("In a collection", "En collection"));
    fait(L("Holders since 2021", "Détenteurs depuis 2021"), h > 1 && h < 255 ? N(h - 1) : "0");
    fait(L("Last change of hands", "Dernier changement"), h === 2 ? L("Never moved", "Jamais bougé") : h > 2 && h < 255 && k ? mois(k) : "–");
    fait(L("Put up for sale", "Mis en vente"), L(v === 1 ? "Once" : v + " times", v + " fois"));
    const s = motifs(n, o[3], o); rempli($("#se"), s.length ? s.map((x) => [n, x]) : [[n, L("No known reference. That is most numbers, and worth knowing before you pay more for one.", "Aucune référence connue. C’est le cas de la plupart des numéros, et c’est bon à savoir avant de payer plus cher.")]]);
    const so = o[3] - o[6], pc = (a) => Math.round((100 * a) / so) + (fr ? "\u00a0%" : "%"), l = [];
    l.push([pc(o[7]), L("of the released mints have had a single holder", "des mints sortis n’ont eu qu’un détenteur")]);
    if (h > 2 && h < 255) { let pl = 0; for (const z of r.h) if (z < 255 && z >= h) pl++; l.push([N(pl), L("mints of this item have had as many holders or more", "mints de cet objet ont eu autant de détenteurs ou plus")]); }
    if (o[9] > 2) l.push([o[10], L(`the most travelled mint, with ${o[9]} holders`, `le mint qui a le plus voyagé, avec ${o[9]} détenteurs`), o[10]]);
    for (const i of o[16].slice(0, 2)) if (W.a[i][0] !== n && W.a[i][0] <= o[3]) l.push([W.a[i][0], W.a[i][1], W.a[i][0]]);
    if (o[13]) l.push([new Intl.NumberFormat(fr ? "fr-FR" : "en-US", { style: "currency", currency: "USD", currencyDisplay: "narrowSymbol", maximumFractionDigits: o[13] % 1 ? 2 : 0 }).format(o[13]), L("the lowest asking price today, for any number", "le prix demandé le plus bas aujourd’hui, tous numéros confondus")]);
    rempli($("#co"), l);
    document.title = `${o[1]} #${n} | VeVe Tracker`;
  }
  q.addEventListener("input", chercher); q.addEventListener("focus", () => { q.select(); chercher(); });
  m.addEventListener("input", () => { m.value = m.value.replace(/\D/g, "").slice(0, 6); montrer(); });
  f.addEventListener("submit", (ev) => { ev.preventDefault(); const b = $("button", ls); if (!ls.hidden && b) b.click(); else montrer(); });
  f.addEventListener("keydown", (ev) => { const b = $$("button", ls), i = b.indexOf(document.activeElement); if (ev.key === "Escape") fermer(); if (!ls.hidden && (ev.key === "ArrowDown" || ev.key === "ArrowUp")) { ev.preventDefault(); const j = i + (ev.key === "ArrowDown" ? 1 : -1); (b[j] || q).focus(); } });
  document.addEventListener("click", (ev) => { if (!f.contains(ev.target)) fermer(); });
  const v = f.dataset.v, lire = (u) => fetch(u + "?v=" + v).then((r) => { if (!r.ok) throw 0; return r.json(); });
  const depuis = () => { const [i, n] = location.hash.slice(1).split("/"); const o = O.find((x) => x[0] === i); if (o) { cur = o; q.value = o[1]; m.value = n || "1"; montrer(); } return !!o; };
  Promise.all([lire("/d/objects.json"), lire(`/d/words-${f.dataset.l}.json`)]).then(([a, w]) => {
    O = a.o; mq = a.m; W = w; no.textContent = "";
    if (!depuis() && !location.hash) { const o = O.find((x) => x[0] === "c898af60") || O[0]; cur = o; q.value = o[1]; montrer(); }
    return lire("/d/comics.json").then((c) => { O = O.concat(c); if (!cur) depuis(); });
  }).catch(() => { no.textContent = L("The list did not load. Reload the page.", "La liste n’a pas chargé. Recharge la page."); });
}
})();
