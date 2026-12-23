"use strict";
(() => {
  const k = document.querySelector("[data-quand]"); if (!k) return;
  const L = JSON.parse(k.dataset.quand), a = k.querySelector("a"), t = k.querySelector(".t"), p = (n) => String(n).padStart(2, "0");
  const tour = () => {
    const m = Date.now(), x = L.find((y) => y[0] > m); if (!x) { k.hidden = true; return; }
    const s = Math.floor((x[0] - m) / 1000), j = Math.floor(s / 86400); a.textContent = x[1];
    t.textContent = (j ? j + "d " : "") + p(Math.floor(s / 3600) % 24) + ":" + p(Math.floor(s / 60) % 60) + ":" + p(s % 60);
  };
  tour(); setInterval(tour, 1000);
})();
