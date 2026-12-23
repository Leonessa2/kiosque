"use strict";
(() => {
  const cv = document.querySelector("#champ"); if (!cv) return;
  const x = cv.getContext("2d"), ch = document.querySelector("#num"), q = document.querySelector(".q"), r = document.querySelector(".r"), A = "0123456789abcdefghijklmnopqrstuvwxyz"; let H = "", N = 0, C = 0, L = 0, P = 0, sel = 0, max = 1;
  const coul = (h) => (h === 35 ? "#3a1410" : h === 0 ? "#1b2b38" : h === 1 ? "#1f7fc4" : `hsl(${188 - (h - 2) * 21} 95% ${62 + h}%)`);
  const mesurer = () => { const w = cv.clientWidth, d = Math.min(2, window.devicePixelRatio || 1); C = w > 700 ? 105 : 60; L = Math.ceil(N / C); P = (w * d) / C; cv.width = Math.round(w * d); cv.height = Math.round(P * L); };
  const peindre = () => {
    x.clearRect(0, 0, cv.width, cv.height); const t = P * 0.8;
    for (let i = 0; i < N; i++) { const h = A.indexOf(H[i]), X = (i % C) * P, Y = Math.floor(i / C) * P; x.fillStyle = coul(h); const k = h === 35 ? t * 0.55 : t; x.fillRect(X + (P - k) / 2, Y + (P - k) / 2, k, k); }
    if (sel) { const i = sel - 1, X = (i % C) * P, Y = Math.floor(i / C) * P; x.strokeStyle = "#fff"; x.lineWidth = Math.max(2, P * 0.28); x.strokeRect(X - P * 0.25, Y - P * 0.25, P * 1.5, P * 1.5); }
  };
  const dire = (n, taper) => {
    if (!(n >= 1 && n <= N)) { q.textContent = "?"; r.textContent = `Type a number from 1 to ${N.toLocaleString("en-US")}.`; return; }
    sel = n; const h = A.indexOf(H[n - 1]); q.textContent = "#" + n.toLocaleString("en-US");
    r.textContent = h === 35 ? "Burned. Nobody will ever own this one again." : h === 0 ? "Never left VeVe’s own stock." : h === 1 ? "One owner, who never let it go." : h === max ? `${h} owners. The best travelled of them all.` : `${h} owners so far.`;
    if (!taper) ch.value = n; peindre();
  };
  const sous = (ev) => { const b = cv.getBoundingClientRect(), c = Math.floor(((ev.clientX - b.left) / b.width) * C), l = Math.floor(((ev.clientY - b.top) / b.height) * L), n = l * C + c + 1; if (n >= 1 && n <= N && n !== sel) dire(n); };
  fetch(cv.dataset.u).then((y) => y.json()).then((d) => {
    H = d.h; N = H.length; for (const c of new Set(H)) { const v = A.indexOf(c); if (v < 35 && v > max) max = v; } mesurer(); dire(d.debut);
    cv.addEventListener("pointermove", sous); cv.addEventListener("pointerdown", sous); ch.addEventListener("input", () => dire(parseInt(ch.value.replace(/\D/g, ""), 10), true));
    let w = cv.clientWidth; window.addEventListener("resize", () => { if (cv.clientWidth !== w) { w = cv.clientWidth; mesurer(); peindre(); } });
  }).catch(() => { r.textContent = "The record could not be loaded. Please refresh the page."; });
})();
