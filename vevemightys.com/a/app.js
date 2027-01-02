"use strict";
(() => {
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)], CLE = "mightys-club";
let etat = { o: [], n: "", f: "" };
try { etat = Object.assign(etat, JSON.parse(localStorage.getItem(CLE) || "{}")); } catch (_) {}
const garder = () => { try { localStorage.setItem(CLE, JSON.stringify(etat)); } catch (_) {} };
const RANGS = [[0, "Newcomer"], [1, "Recruit"], [10, "Sidekick"], [25, "Hero"], [50, "Champion"]];
const rang = (n, t) => (n >= t ? "Mighty" : RANGS.filter((r) => n >= r[0]).pop()[1]);
// --- l'album : une silhouette par figurine
const alb = $("#album");
if (alb) {
  const b = $$(".fg", alb), t = b.length, h = location.hash.match(/^#have=([\w.]+)$/);
  let vu = new Set(etat.o), autre = false;
  if (h) { vu = new Set(h[1].split(".")); autre = true; $("#autre").hidden = false; }
  const maj = () => {
    let manque = 0; b.forEach((x) => { const ok = vu.has(x.dataset.c); x.setAttribute("aria-pressed", ok); if (!ok) manque += +x.dataset.p; });
    const n = b.filter((x) => vu.has(x.dataset.c)).length;
    $("#nb").textContent = `${n} of ${t}`; $("#rg").textContent = rang(n, t); $("#rs").textContent = n === t ? "Album complete" : "$" + Math.round(manque).toLocaleString("en-US") + " to finish, at today’s floor prices"; $(".bar i").style.setProperty("--p", (100 * n) / t + "%");
  };
  b.forEach((x) => x.addEventListener("click", () => { if (autre) return; const c = x.dataset.c; vu.has(c) ? vu.delete(c) : vu.add(c); etat.o = [...vu]; garder(); maj(); }));
  $("#lien").addEventListener("click", async (ev) => { const u = location.origin + location.pathname + "#have=" + [...vu].join("."); try { await navigator.clipboard.writeText(u); ev.target.textContent = "Link copied"; } catch (_) { prompt("Copy this link", u); } });
  $("#mien").addEventListener("click", () => { history.replaceState(null, "", location.pathname); location.reload(); });
  maj();
}
// --- la carte de membre
const cv = $("#carte");
if (cv) {
  const g = cv.getContext("2d"), nom = $("#nom"), fav = $("#fav"), W = 1200, H = 756, t = +cv.dataset.t, C = JSON.parse(cv.dataset.c);
  nom.value = etat.n; if (etat.f && [...fav.options].some((o) => o.value === etat.f)) fav.value = etat.f;
  const im = {}; const image = (u) => (im[u] = im[u] || new Promise((r) => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(null); i.src = u; }));
  const T = (x, px, X, Y, c, max) => { g.fillStyle = c; do { g.font = `${px}px "Titan One", sans-serif`; px -= 4; } while (max && g.measureText(x).width > max && px > 24); g.fillText(x, X, Y); };
  let j = 0;
  const peindre = async () => {
    const moi = ++j, o = fav.selectedOptions[0], k = C[o.dataset.k], i = await image(o.dataset.i); try { await document.fonts.load('60px "Titan One"'); } catch (_) {} if (moi !== j) return;
    const n = etat.o.length, r = rang(n, t); g.clearRect(0, 0, W, H); g.fillStyle = k[0]; g.fillRect(0, 0, W, H);
    g.save(); g.globalAlpha = 0.16; g.fillStyle = k[1]; g.translate(810, 390); for (let a = 0; a < 16; a++) { g.rotate(Math.PI / 8); g.beginPath(); g.moveTo(0, 0); g.lineTo(1100, -90); g.lineTo(1100, 90); g.fill(); } g.restore();
    if (i) { const s = Math.min(560 / i.width, 640 / i.height), w = i.width * s, h = i.height * s; g.save(); g.shadowColor = "rgba(0,0,0,.4)"; g.shadowBlur = 30; g.shadowOffsetY = 24; g.drawImage(i, 850 - w / 2, 700 - h, w, h); g.restore(); }
    T("MIGHTYS CLUB", 64, 56, 108, k[1]); T(r, 112, 56, 300, k[1], 520);
    g.fillStyle = "#1d1233"; g.beginPath(); g.roundRect(56, 540, 520, 150, 28); g.fill(); T((nom.value || "Your name").slice(0, 22), 58, 88, 612, "#fff", 460); g.fillStyle = "#ffcf24"; g.font = '700 30px Figtree, sans-serif'; g.fillText(`${n} of ${t} collected`, 88, 662);
    g.fillStyle = k[1]; g.font = '800 30px Figtree, sans-serif'; g.fillText("Favourite: " + o.textContent.slice(0, 30), 58, 360);
  };
  const ch = () => { etat.n = nom.value.slice(0, 22); etat.f = fav.value; garder(); peindre(); };
  nom.addEventListener("input", ch); fav.addEventListener("change", ch); peindre();
  $("#png").addEventListener("click", (ev) => { ev.preventDefault(); cv.toBlob((b) => { const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = "mightys-club-card.png"; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }); });
  const li = $$(".gr li"), ici = rang(etat.o.length, t); li.forEach((x) => x.classList.toggle("ici", x.dataset.r === ici));
}
const un = $("#jai");
if (un) { const c = un.dataset.c, m = () => { const ok = etat.o.includes(c); un.textContent = ok ? "In my album" : "I have this one"; un.setAttribute("aria-pressed", ok); }; un.addEventListener("click", () => { etat.o = etat.o.includes(c) ? etat.o.filter((x) => x !== c) : [...etat.o, c]; garder(); m(); }); m(); }
})();
