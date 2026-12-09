/* Pages autonomes : filtre de destination, comparateur, calculateur, compteurs anonymes (même /event que l'accueil). */
(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const EV = "https://sunset-meta-worker.sweet-frog-ea74.workers.dev/event";
  const vid = () => { try { let v = sessionStorage.getItem("sv"); if (!v) { v = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2)).replace(/-/g, "").slice(0, 16); sessionStorage.setItem("sv", v); } return v; } catch (_) { return ""; } };
  const beacon = (event, extra = {}) => { try { const b = JSON.stringify({ event, v: vid(), p: location.pathname.slice(0, 60), ...extra }); if (!(navigator.sendBeacon && navigator.sendBeacon(EV, new Blob([b], { type: "text/plain" })))) fetch(EV, { method: "POST", body: b, keepalive: true, mode: "cors" }).catch(() => {}); } catch (_) {} };
  const money = (n) => Math.round(n).toLocaleString("fr-CA").replace(/\u202f|\u00a0/g, " ") + " $ US";
  const pd = $("#pg-data"); const pid = pd ? JSON.parse(pd.textContent).id : "";
  if (pid) beacon(`projet-${pid}-vu`);
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[data-kind]"); if (!a || !pid) return;
    beacon(`doc-${a.dataset.kind}-${pid}`);
  });
  /* Destinations */
  const chips = $$(".pg-chip[data-dest]"), dests = $$(".pg-dest");
  const setDest = (slug) => { chips.forEach((c) => c.classList.toggle("is-on", c.dataset.dest === slug)); dests.forEach((d) => { d.hidden = !!slug && d.dataset.dest !== slug; }); const s = $("#cmpDest"); if (s && [...s.options].some((o) => o.value === slug)) { s.value = slug; s.dispatchEvent(new Event("change")); } };
  chips.forEach((c) => c.addEventListener("click", () => { setDest(c.dataset.dest); if (c.dataset.dest) beacon("destination", { dest: c.dataset.dest }); }));
  /* Comparateur */
  const tb = $("#cmpTable tbody");
  if (tb) {
    const rows = [...tb.rows], orig = rows.slice();
    const apply = () => { const d = $("#cmpDest").value, s = $("#cmpSort").value; const list = s ? rows.slice().sort((a, b) => { const v = (r) => (r.dataset.price === "" ? (s === "asc" ? 1e12 : -1e12) : +r.dataset.price); return (v(a) - v(b)) * (s === "asc" ? 1 : -1); }) : orig; list.forEach((r) => { r.hidden = !!d && r.dataset.dest !== d; tb.appendChild(r); }); };
    $("#cmpDest").addEventListener("change", apply); $("#cmpSort").addEventListener("change", apply);
  }
  /* Calculateur */
  const cd = $("#calcData");
  if (cd) {
    const D = JSON.parse(cd.textContent), P = $("#cProj"), X = $("#cPrice"), L = $("#cPlan"), O = $("#cOut");
    const q = new URLSearchParams(location.search).get("projet"); if (q && D[q]) P.value = q;
    const FEES = { "République dominicaine": [[1, 2], [3, 5], [3, 3]], "Mexique": [[1, 2], [3, 5], [2, 4]] };
    const fill = () => { const p = D[P.value]; X.value = p.price; L.innerHTML = p.plans.length ? p.plans.map((pl, i) => `<option value="${i}">${pl.name} (${pl.steps.map((s) => s[0]).join("/")})</option>`).join("") : '<option value="">Plan non publié par le promoteur</option>'; calc(); };
    const calc = () => {
      const p = D[P.value], price = Math.max(0, +X.value || 0), pl = p.plans[+L.value];
      let h = `<h3>${p.name} · ${money(price)}</h3>`;
      h += pl ? `<table>${pl.steps.map((s) => `<tr><td>${s[0]} % · ${s[1]}</td><td>${money(price * s[0] / 100)}</td></tr>`).join("")}</table>` : "<p>Le plan de paiement de ce projet n'est pas publié : Mathieu le transmet par écrit sur demande.</p>";
      const f = FEES[p.country];
      if (f) {
        const tr = p.confotur ? [0, 0] : f[2];
        const lo = f[0][0] + f[1][0] + tr[0], hi = f[0][1] + f[1][1] + tr[1];
        h += `<h4>Frais à prévoir (repères)</h4><table><tr><td>Frais juridiques (1 à 2 %)</td><td>${money(price * .01)} à ${money(price * .02)}</td></tr><tr><td>Frais de clôture (3 à 5 %)</td><td>${money(price * .03)} à ${money(price * .05)}</td></tr><tr><td>Taxe de transfert ${p.confotur ? "(0 % : projet CONFOTUR, à confirmer)" : `(${tr[0] === tr[1] ? "environ " + tr[0] : tr[0] + " à " + tr[1]} %)`}</td><td>${money(price * tr[0] / 100)}${tr[0] !== tr[1] ? " à " + money(price * tr[1] / 100) : ""}</td></tr><tr><td><strong>Total estimé avec frais</strong></td><td>${money(price * (1 + lo / 100))} à ${money(price * (1 + hi / 100))}</td></tr></table>`;
      } else h += "<p>Les frais sont confirmés par écrit avant la réservation.</p>";
      O.innerHTML = h;
    };
    P.addEventListener("change", fill); L.addEventListener("change", calc); X.addEventListener("input", calc); fill();
  }
  /* Destination demandée dans l'adresse (#las-terrenas…) : appliquée après la mise en place du comparateur. */
  const h = location.hash.slice(1); if (h && chips.some((c) => c.dataset.dest === h)) setDest(h);
})();
