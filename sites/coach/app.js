"use strict";
(() => {
  const f = document.querySelector("#test"); if (!f) return;
  const Q = [...f.querySelectorAll("fieldset")], c = f.querySelector(".cou i"), r = document.querySelector("#res"), D = JSON.parse(f.dataset.d); let n = 0, s = 0; const pr = [];
  const aller = () => { Q.forEach((q, i) => q.classList.toggle("on", i === n)); c.style.width = (100 * n) / Q.length + "%"; if (n) Q[n] && Q[n].querySelector("button").focus({ preventScroll: true }); };
  const fin = () => {
    f.hidden = true; const k = s >= 13 ? 2 : s >= 7 ? 1 : 0, p = D.p[k]; r.querySelector(".t").textContent = p[0]; r.querySelector("p").textContent = p[1]; const ol = r.querySelector("ol"); ol.innerHTML = "";
    pr.map((v, i) => [v, i]).sort((a, b) => a[0] - b[0] || a[1] - b[1]).slice(0, 3).forEach(([, i]) => { const li = document.createElement("li"); li.textContent = D.e[i]; ol.append(li); });
    const a = r.querySelector("a.b"); a.href = p[2]; a.textContent = p[3]; r.classList.add("on"); r.focus({ preventScroll: true }); r.scrollIntoView({ block: "start" });
  };
  f.addEventListener("click", (ev) => { const b = ev.target.closest("button"); if (!b) return; const v = +b.dataset.v; s += v; pr.push(v); n++; n < Q.length ? aller() : fin(); });
  aller();
})();
