/* ---------- Réglages à brancher ----------
   LEAD_ENDPOINT : URL complète du POST /lead du Worker Sunset (ex. https://<worker>.workers.dev/lead).
   Les clics (Calendly, WhatsApp, appel) partent vers le même hôte, route /event. Vide = repli par courriel.
   META_PIXEL_ID : identifiant du pixel Meta de Sunset/Mathieu (PAS celui d'iFiveMe). Vide = aucun pixel chargé. */
const LEAD_ENDPOINT = "https://sunset-meta-worker.sweet-frog-ea74.workers.dev/lead";
const META_PIXEL_ID = "1124685616721962";
const EVENT_ENDPOINT = LEAD_ENDPOINT.replace(/\/lead\/?$/, "/event");
const FALLBACK_MAIL = "mlarochelle@sunsetrealestate.ca";
/* Cloudflare Web Analytics (gratuit, sans cookie) : coller ici le jeton du site pour l'activer; vide = non chargé.
   Les compteurs anonymes du Worker (/event) fonctionnent dans tous les cas. */
const CF_BEACON_TOKEN = "";
/* Flux des fiches projets en temps réel (Worker Sunset, cache 5 min, mis à jour sans redéploiement du site).
   Si le flux ne répond pas en 3,5 s, le site garde le repli statique intégré dans data.js. */
const PROJECTS_FEED_URL = "https://sunset-meta-worker.sweet-frog-ea74.workers.dev/projects-live.json";

/* Le démarrage attend le premier affichage (rAF puis tâche suivante) : le texte du héros peint d'abord, le JavaScript lourd ensuite. */
const boot = () => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const finePointer = matchMedia("(hover: hover) and (pointer: fine)").matches;
  const hasGsap = typeof window.gsap !== "undefined";
  if (reduced || !hasGsap) document.documentElement.classList.add("reduced");

  /* ---------- Images : <picture> AVIF + WebP avec repli sur le JPEG d'origine (manifeste généré dans data.js) ---------- */
  const IMGS = window.IMGS || {};
  const pic = (src, sizes, alt, { lazy = true, cls = "", low = false, wrap = "" } = {}) => {
    const m = IMGS[src];
    const attr = `src="${src}" alt="${alt}"${m ? ` width="${m[0]}" height="${m[1]}"` : ""}${lazy ? ' loading="lazy" decoding="async"' : ""}${low ? ' fetchpriority="low"' : ""}${cls ? ` class="${cls}"` : ""}`;
    if (!m) return `<img ${attr}>`;
    const stem = src.slice(7, -4);
    const set = (ext) => m[2].map((w) => `assets/_opt/${stem}-${w}.${ext} ${w}w`).join(", ");
    return `<picture${wrap ? ` class="${wrap}"` : ""}><source type="image/avif" srcset="${set("avif")}" sizes="${sizes}"><source type="image/webp" srcset="${set("webp")}" sizes="${sizes}"><img ${attr}></picture>`;
  };

  /* ---------- Render projects ---------- */
  const track = $("#projectsTrack");
  PROJECTS.forEach((p, i) => {
    const card = document.createElement("button");
    card.type = "button";
    card.className = "pcard";
    card.dataset.open = p.id;
    card.innerHTML = `
      <div class="pcard__media">
        ${pic(p.cover, "(max-width: 767px) 84vw, 720px", `${p.name}, ${p.location}`)}
        <div class="pcard__tag"><span>${p.stage}</span><span>${p.type}</span></div>
        <span class="pcard__num" aria-hidden="true">${String(i + 1).padStart(2, "0")}</span>
      </div>
      <div class="pcard__body">
        <div><h3>${p.name}</h3><p class="loc">${p.location}</p></div>
        <div class="pcard__price"><small>${/^\d/.test(p.price) ? "À partir de" : "Prix"}</small><strong>${p.price}</strong></div>
      </div>`;
    track.appendChild(card);
  });
  const end = document.createElement("div");
  end.className = "pcard pcard--end";
  end.innerHTML = `<span class="eyebrow" style="color:var(--ink)">Et bien plus</span>
    <h3>Las Terrenas, Dubaï…</h3>
    <p style="margin:0;font-weight:500">Mathieu a accès à l'ensemble des projets du réseau Sunset. Dites-lui ce que vous cherchez.</p>
    <a class="btn btn--dark" href="https://calendly.com/mlarochelle-sunsetrealestate" target="_blank" rel="noopener">Recevoir une sélection <span class="arrow" aria-hidden="true">→</span></a>`;
  track.appendChild(end);

  /* ---------- Render destinations ---------- */
  const list = $("#destList");
  const float = $("#destFloat");
  const destLabel = (d) => `${d.name}${d.accent ? ` ${d.accent}` : ""}`;
  const destGo = (d) => { const n = (d.projects || []).length; return n === 1 ? "Voir la fiche" : n > 1 ? `Voir les ${n} projets` : "Recevoir une sélection"; };
  DESTINATIONS.forEach((d, i) => {
    /* Chaque destination est un vrai bouton (clavier, lecteur d'écran) : 1 projet → sa fiche, plusieurs → projets filtrés, aucun → formulaire prérempli. */
    const row = document.createElement("button");
    row.type = "button";
    row.className = "drow";
    row.dataset.i = i;
    row.dataset.dest = i;
    row.setAttribute("aria-label", `${destLabel(d)} : ${destGo(d).toLowerCase()}`);
    row.innerHTML = `<span class="drow__n">${String(i + 1).padStart(2, "0")}</span>
      <span class="drow__name">${d.name}${d.accent ? ` <span class="serif">${d.accent}</span>` : ""}</span>
      <span class="drow__meta">${d.meta}<b class="drow__go">${destGo(d)} <span aria-hidden="true">→</span></b></span>
      ${pic(d.img, "84px", "", { wrap: "drow__thumb" })}`;
    list.appendChild(row);
    float.insertAdjacentHTML("beforeend", pic(d.img, "340px", "", { low: true }));
  });

  /* ---------- Modal ---------- */
  const modal = $("#modal");
  const modalContent = $("#modalContent");
  let lastFocus = null;
  /* ---------- Fiches « client bleu » : flux projects-live.json (temps réel) avec repli statique (data.js) ---------- */
  let currentId = "";
  let projST = null; // ScrollTrigger de la rangée horizontale des projets (bureau)
  let FEED = window.PROJECT_FEED || { projects: [] };
  const num = (n) => Math.round(n).toLocaleString("fr-CA").replace(/[\u202f\u00a0, ]/g, "\u00a0");
  const usd = (n) => n == null ? "—" : `${num(n)}\u00a0$\u00a0US`;
  const range = (a, b, f = usd) => (a === b ? f(a) : `${f(a)} à ${f(b)}`);
  const prange = (a, b) => (a == null ? "—" : b == null ? `dès ${usd(a)}` : a === b ? usd(a) : `${num(a)} – ${num(b)}\u00a0$\u00a0US`);
  const esc = (t) => String(t ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const detailsFor = (id) => (FEED.projects || []).find((x) => x.id === id);
  const applyFeedToCards = () => {
    PROJECTS.forEach((p) => {
      const d = detailsFor(p.id);
      if (!d || !d.price_from_usd) return;
      p.price = usd(d.price_from_usd);
      const el = $(`.pcard[data-open="${p.id}"] .pcard__price strong`);
      if (el) el.textContent = p.price;
    });
  };
  applyFeedToCards();
  if (window.fetch) {
    const ctl = window.AbortController ? new AbortController() : null;
    const t = setTimeout(() => ctl?.abort(), 3500);
    fetch(PROJECTS_FEED_URL, { cache: "no-cache", signal: ctl?.signal })
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((j) => {
        if (!(j && Array.isArray(j.projects) && j.projects.length)) return;
        if ((j.schema || 2) >= (FEED.schema || 2)) { FEED = j; window.__feedSource = "worker"; }
        else {
          /* Flux du Worker d'un schéma plus ancien que le repli intégré (ex. schéma 2 tant que le flux v3 n'est pas poussé au Worker) : on garde la fiche v3
             (plans, documents hébergés, nouveaux projets) et on ne reprend du Worker que les prix et disponibilités à jour. */
          j.projects.forEach((w) => {
            const d = detailsFor(w.id);
            if (!d) return;
            if (w.price_from_usd) d.price_from_usd = w.price_from_usd;
            if (w.facts && w.facts.available_units != null) d.facts.available_units = w.facts.available_units;
            (w.units || []).forEach((wu) => { const du = (d.units || []).find((x) => x.label === wu.label); if (du) { du.price_usd = wu.price_usd; du.available = wu.available; du.total = wu.total; } });
          });
          window.__feedSource = "worker-merge";
        }
        applyFeedToCards();
      })
      .catch(() => {})
      .finally(() => clearTimeout(t));
  }
  const DOC_ICON = { pdf: "PDF", plan: "Plan", "3d": "3D", live: "Live", video: "Vidéo" };
  const dossier = (p, d) => {
    const f = d.facts || {};
    const units = (d.units || []).map((x) => `<tr class="${x.available === 0 ? "is-out" : ""}">
        <th scope="row">${esc(x.label)}${x.note ? `<small>${esc(x.note)}</small>` : ""}</th>
        <td>${x.sqft && x.sqft[0] ? `${x.sqft[0] === x.sqft[1] ? num(x.sqft[0]) : `${num(x.sqft[0])} – ${num(x.sqft[1])}`}\u00a0pi²<small>${x.m2[0] === x.m2[1] ? x.m2[0] : `${x.m2[0]} – ${x.m2[1]}`}\u00a0m²</small>` : "—"}</td>
        <td>${x.price_usd ? prange(x.price_usd[0], x.price_usd[1]) : "—"}</td>
        <td>${x.available == null ? "—" : x.available ? `<b>${x.available}</b>${x.total ? ` / ${x.total}` : ""}` : `<span class="dossier__out">Épuisé</span>`}</td></tr>`).join("");
    const plans = (d.payment_plans || []).map((pl) => `<div class="dossier__plan"><h5>${esc(pl.name)}</h5>
        <div class="dossier__bar">${pl.steps.map(([pc]) => `<span style="flex:${pc}">${pc} %</span>`).join("")}</div>
        <ol>${pl.steps.map(([pc, lbl]) => `<li><b>${pc} %</b> ${esc(lbl)}</li>`).join("")}</ol></div>`).join("");
    const ext = (u) => /^https?:/i.test(u || "");
    const docs = (d.documents || []).map((x) => `<a class="dossier__doc" href="${esc(x.url)}" target="_blank" rel="noopener" data-doc="${esc(x.kind)}">
        <span class="dossier__ico">${DOC_ICON[x.kind] || "Lien"}</span><span><strong>${esc(x.title)}</strong><small>${esc(x.detail)}${x.size ? ` · ${esc(x.size)}` : ""}${ext(x.url) ? " · outil interactif du promoteur" : ""}</small></span><span class="arrow" aria-hidden="true">↗</span></a>`).join("");
    const plansImg = (d.plans || []).map((x) => `<a class="dossier__planimg" href="${esc(x.src)}" target="_blank" rel="noopener"><img src="${esc(x.thumb)}" alt="${esc(x.title)}" loading="lazy" decoding="async"><small>${esc(x.title)}</small></a>`).join("");
    const ul = d.unit_list;
    const unitList = ul && (ul.rows || []).length ? `<h5 class="dossier__h">${esc(ul.title)}</h5>
        <div class="dossier__tablewrap"><table class="dossier__table dossier__table--list"><thead><tr>${ul.columns.map((c) => `<th scope="col">${esc(c)}</th>`).join("")}</tr></thead>
        <tbody>${ul.rows.map((r) => `<tr><th scope="row">${esc(r[0])}</th>${r.slice(1).map((c) => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
        ${ul.note ? `<p class="dossier__src">${esc(ul.note)}</p>` : ""}` : "";
    const where = [d.sector, d.city, d.country].filter(Boolean).join(" · ");
    const factRows = [["Emplacement", where], ["Promoteur", f.developer], ["Livraison", f.delivery], ["Statut", f.status], ["Projet", f.total_units],
      ["Prix d'entrée", d.price_from_usd ? usd(d.price_from_usd) : "Sur demande (Mathieu confirme)"], ["Unités disponibles", f.available_units != null ? `${f.available_units}` : null],
      ["Réservation", f.reservation], ["CONFOTUR", f.confotur], ["Gestion locative", f.rental], ["Ameublement", f.furnished]]
      .filter((r) => r[1]).map(([k, v]) => `<div><small>${k}</small><strong>${esc(v)}</strong></div>`).join("");
    /* Points de Mathieu (7 déc. 2026) : liens directs, publics et sans inscription, vers le master plan, les plans d'unité et la brochure. Aucun bouton si le document n'est pas publié. */
    const dk = d.docs || {};
    const docBtns = [dk.master && [dk.master.url, "Master plan", "plan"], dk.units && [dk.units.url, `Plans d'unité (${dk.units.n})`, "plans-unites"], dk.brochure && [dk.brochure.url, "Brochure PDF", "brochure"]]
      .filter(Boolean).map(([u, l, k]) => `<a class="btn btn--dark dossier__docbtn" href="${esc(u)}" target="_blank" rel="noopener" data-doc="${k}">${esc(l)} <span class="arrow" aria-hidden="true">↗</span></a>`).join("");
    const docBar = docBtns ? `<div class="dossier__cta dossier__docbar" aria-label="Documents du projet">${docBtns}</div>` : `<p class="dossier__note">Le promoteur n'a pas publié de master plan, de plans d'unité ni de brochure pour ce projet : Mathieu peut vous transmettre le dossier.</p>`;
    const tabs = [["apercu", "Vue d'ensemble"], ["unites", "Unités & prix"], ["paiement", "Paiement"], ["documents", "Documents & plans"], ["commodites", "Commodités & lieu"]];
    return `
      ${docBar}
      <div class="dossier__tabs" role="tablist" aria-label="Sections de la fiche">${tabs.map(([k, l], i) => `<button type="button" role="tab" id="tab-${k}" aria-controls="pane-${k}" aria-selected="${i === 0}" tabindex="${i === 0 ? 0 : -1}" data-tab="${k}">${l}</button>`).join("")}</div>
      <section class="dossier__pane is-active" id="pane-apercu" role="tabpanel" aria-labelledby="tab-apercu">
        <p class="dossier__lead">${esc(p.pitch)}</p>
        <div class="modal__facts dossier__facts">${factRows}</div>
      </section>
      <section class="dossier__pane" id="pane-unites" role="tabpanel" aria-labelledby="tab-unites" hidden>
        <div class="dossier__tablewrap"><table class="dossier__table"><thead><tr><th scope="col">Typologie</th><th scope="col">Superficie</th><th scope="col">Prix</th><th scope="col">Dispo</th></tr></thead><tbody>${units}</tbody></table></div>
        <p class="dossier__src">Source : ${esc(d.inventory_source)}.</p>
        ${(d.unit_options || []).length ? `<ul class="dossier__list">${d.unit_options.map((o) => `<li>${esc(o)}</li>`).join("")}</ul>` : ""}
        ${unitList}
      </section>
      <section class="dossier__pane" id="pane-paiement" role="tabpanel" aria-labelledby="tab-paiement" hidden>
        <div class="dossier__plans">${plans}</div>
        ${(d.payment_notes || []).length ? `<ul class="dossier__list">${d.payment_notes.map((o) => `<li>${esc(o)}</li>`).join("")}</ul>` : ""}
        ${f.reservation ? `<p class="dossier__src">Réservation : ${esc(f.reservation)}.</p>` : ""}
      </section>
      <section class="dossier__pane" id="pane-documents" role="tabpanel" aria-labelledby="tab-documents" hidden>
        ${docs ? `<div class="dossier__docs">${docs}</div>` : ""}
        ${plansImg ? `<h5 class="dossier__h">Plans · ${(d.plans || []).length} image${(d.plans || []).length > 1 ? "s" : ""} (touchez pour agrandir)</h5><div class="dossier__plangrid">${plansImg}</div>` : ""}
        ${d.documents_note ? `<p class="dossier__note">${esc(d.documents_note)}</p>` : ""}
        <p class="dossier__src">Documents et plans officiels du promoteur, hébergés sur ce site, consultables librement, sans inscription.</p>
      </section>
      <section class="dossier__pane" id="pane-commodites" role="tabpanel" aria-labelledby="tab-commodites" hidden>
        <ul class="dossier__list dossier__list--cols">${(d.amenities || []).map((o) => `<li>${esc(o)}</li>`).join("")}</ul>
        ${(d.location || []).length ? `<h5 class="dossier__h">Emplacement · ${esc(where || p.location)}</h5><div class="dossier__dist">${d.location.map(([k, v]) => `<div><strong>${esc(v)}</strong><small>${esc(k)}</small></div>`).join("")}</div>` : ""}
      </section>
      <p class="dossier__src">${esc(FEED.disclaimer || "")} Mise à jour : ${esc(FEED.updated_label || "")}.</p>
      <div class="dossier__cta">
        <span>Une question? Sans engagement :</span>
        <button type="button" class="btn btn--dark" data-ryan>Parler à Ryan</button>
        <a class="btn btn--ghost-dark" href="https://calendly.com/mlarochelle-sunsetrealestate" target="_blank" rel="noopener">Réserver un appel</a>
        <a class="btn btn--ghost-dark" href="/formulaire">Questionnaire 2 min</a>
      </div>
      <p class="dossier__src"><a href="/projets/${esc(p.id)}">Ouvrir la fiche complète de ${esc(p.name)} (page à partager)</a> · <a href="/explorer#comparer">Comparer tous les projets</a></p>`;
  };
  const openModal = (id) => {
    const p = PROJECTS.find((x) => x.id === id);
    if (!p) return;
    const d = detailsFor(id);
    currentId = id;
    lastFocus = document.activeElement;
    modalContent.innerHTML = `
      <div class="modal__hero">${pic(p.gallery[0], "(min-width: 900px) 92vw, 100vw", p.name, { lazy: false })}
        <div class="modal__title"><span class="eyebrow" style="color:#fff">${p.stage} · ${p.type}</span><h3 id="modalTitle">${p.name}</h3></div>
      </div>
      <div class="modal__body">
        <div class="dossier">${d ? dossier(p, d) : `<p style="margin-top:0;font-size:1.2rem;line-height:1.5;font-weight:500;color:var(--ink)">${p.pitch}</p>`}</div>
        <div class="modal__gallery">${p.gallery.map((g, i) => pic(g, "(min-width: 900px) 46vw, 100vw", `${p.name}, image ${i + 1}`)).join("")}</div>
      </div>`;
    modal.classList.add("is-open");
    lenis?.stop();
    if (hasGsap && !reduced) {
      gsap.fromTo(".modal__panel", { yPercent: 12, opacity: 0 }, { yPercent: 0, opacity: 1, duration: .8, ease: "expo.out" });
      gsap.fromTo(".modal__back", { opacity: 0 }, { opacity: 1, duration: .4 });
      gsap.fromTo(".modal__gallery img", { y: 40, opacity: 0 }, { y: 0, opacity: 1, stagger: .07, duration: .8, delay: .2, ease: "expo.out" });
    }
    $(".modal__close").focus();
  };
  const selectTab = (btn) => {
    const wrap = btn.closest(".dossier");
    $$("[role=tab]", wrap).forEach((b) => { const on = b === btn; b.setAttribute("aria-selected", on); b.tabIndex = on ? 0 : -1; });
    $$(".dossier__pane", wrap).forEach((pn) => { const on = pn.id === `pane-${btn.dataset.tab}`; pn.hidden = !on; pn.classList.toggle("is-active", on); });
  };
  modal.addEventListener("click", (e) => {
    const tb = e.target.closest("[data-tab]");
    if (tb) selectTab(tb);
    if (e.target.closest("[data-ryan]")) { closeModal(); const h = document.getElementById("sunset-ryan-chat"); const b = (h?.shadowRoot || h)?.querySelector("button.btn"); if (b) setTimeout(() => b.click(), 60); else location.href = "/formulaire"; }
  });
  modal.addEventListener("keydown", (e) => {
    const tb = e.target.closest("[role=tab]");
    if (!tb || !["ArrowRight", "ArrowLeft"].includes(e.key)) return;
    const all = $$("[role=tab]", modal); const i = all.indexOf(tb);
    const n = all[(i + (e.key === "ArrowRight" ? 1 : all.length - 1)) % all.length]; n.focus(); selectTab(n);
  });
  const closeModal = () => {
    modal.classList.remove("is-open");
    lenis?.start();
    lastFocus?.focus();
  };
  /* ---------- Destinations → fiches internes ---------- */
  /* Bandeau flottant (sous la barre du haut) tant que les projets d'une destination sont en surbrillance. */
  const filterBar = document.createElement("p");
  filterBar.className = "projects__filter"; filterBar.hidden = true; filterBar.setAttribute("role", "status");
  document.body.appendChild(filterBar);
  let filterAt = 0;
  let seenProjects = false;
  const clearDest = () => { track.classList.remove("is-filtered"); $$(".pcard", track).forEach((c) => c.classList.remove("is-match")); filterBar.hidden = true; seenProjects = false; };
  /* N'efface le filtre que si la personne a réellement vu la section Projets, puis l'a quittée.
     Sinon le bandeau disparaîtrait au bout de 3 s alors qu'on reste dans Destinations (les projets sont hors écran, au-dessus). */
  if (window.IntersectionObserver) new IntersectionObserver((en) => { if (en[0].isIntersecting) seenProjects = true; else if (seenProjects && !filterBar.hidden && Date.now() - filterAt > 3000) clearDest(); }).observe($("#projets"));
  filterBar.addEventListener("click", (e) => { if (e.target.closest("[data-clear]")) clearDest(); });
  const scrollToY = (y) => (lenis ? lenis.scrollTo(y, { duration: 1.2 }) : scrollTo({ top: y, behavior: reduced ? "auto" : "smooth" }));
  const goDest = (d) => {
    const ids = (d.projects || []).filter((id) => PROJECTS.some((p) => p.id === id));
    beacon("destination", { dest: destLabel(d), n: ids.length });
    if (ids.length === 1) { openModal(ids[0]); projectEvent(ids[0], "ouvert"); return; }
    if (!ids.length && d.page) { location.href = d.page; return; }
    if (!ids.length) {
      const sel = $("#f-dest");
      if (sel) { const o = [...sel.options].find((x) => x.text === d.select); if (o) sel.value = o.value || o.text; }
      const form = $("#contactForm");
      if (!form) { location.href = "/formulaire"; return; }
      scrollToY(form.getBoundingClientRect().top + scrollY - 100);
      setTimeout(() => $("#f-nom")?.focus({ preventScroll: true }), reduced ? 0 : 1300);
      return;
    }
    const cards = $$(".pcard[data-open]", track);
    cards.forEach((c) => c.classList.toggle("is-match", ids.includes(c.dataset.open)));
    track.classList.add("is-filtered");
    filterBar.innerHTML = `<span><b>${esc(destLabel(d))}</b> · ${ids.length} projets en surbrillance</span> <button type="button" class="btn btn--ghost" data-clear>Voir tous les projets</button>`;
    filterBar.hidden = false; filterAt = Date.now(); seenProjects = false;
    const first = cards.find((c) => c.classList.contains("is-match"));
    /* Ne pas remonter vers #projets (section déjà passée). Le bandeau fixe signale le filtre ;
       le défilement horizontal du rail mobile n'affecte pas la position verticale de la page. */
    if (first) track.scrollTo({ left: Math.max(0, first.offsetLeft - 20), behavior: "auto" });
  };
  list.addEventListener("click", (e) => { const r = e.target.closest("[data-dest]"); if (r) { e.preventDefault(); goDest(DESTINATIONS[+r.dataset.dest]); } });

  document.addEventListener("click", (e) => {
    const opener = e.target.closest("[data-open]");
    if (opener) { openModal(opener.dataset.open); projectEvent(opener.dataset.open, "ouvert"); }
    if (e.target.closest("[data-close]")) closeModal();
  });
  document.addEventListener("keydown", (e) => {
    if (!modal.classList.contains("is-open")) return;
    if (e.key === "Escape") closeModal();
    if (e.key === "Tab") {
      const f = $$("a, button", modal);
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  /* ---------- Pixel Meta : chargé seulement avec l'accord du visiteur (Loi 25) ---------- */
  const CONSENT_KEY = "sunset-pixel-consent";
  const readConsent = () => { try { return localStorage.getItem(CONSENT_KEY); } catch (_) { return null; } };
  const saveConsent = (v) => { try { localStorage.setItem(CONSENT_KEY, v); } catch (_) { /* ignore */ } };
  /* Événements du pixel + relais serveur (API de conversions) : même event_id des deux côtés pour que Meta ne compte qu'une fois. */
  const CAPI_ENDPOINT = LEAD_ENDPOINT ? LEAD_ENDPOINT.replace(/\/lead$/, "/capi") : "";
  const newId = () => (window.crypto && crypto.randomUUID ? crypto.randomUUID() : `${Date.now()}-${Math.random().toString(36).slice(2)}`);
  const cookie = (n) => { const m = document.cookie.match(new RegExp(`(?:^|; )${n}=([^;]*)`)); return m ? decodeURIComponent(m[1]) : ""; };
  const metaIds = () => ({ fbp: cookie("_fbp"), fbc: cookie("_fbc") });
  /* custom = événement personnalisé (trackCustom); params = données sans renseignement personnel (nom du projet, profondeur). */
  const pixel = (name, eventId = newId(), params = {}, custom = false) => {
    try {
      if (!(META_PIXEL_ID && window.fbq && readConsent() === "yes")) return eventId;
      fbq(custom ? "trackCustom" : "track", name, params, { eventID: eventId });
      if (CAPI_ENDPOINT && name !== "Lead") {
        fetch(CAPI_ENDPOINT, { method: "POST", body: JSON.stringify({ event_name: name, event_id: eventId, url: location.origin + location.pathname, pixel_consent: true, custom_data: params, ...metaIds() }), keepalive: true, mode: "cors" }).catch(() => {});
      }
    } catch (_) { /* ignore */ }
    return eventId;
  };
  const loadPixel = () => {
    if (window.fbq) return;
    !(function (f, b, e, v, n, t, s) {
      n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = true; n.version = "2.0"; n.queue = [];
      t = b.createElement(e); t.async = true; t.src = v; s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
    })(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
    fbq("init", META_PIXEL_ID); pixel("PageView");
  };
  if (META_PIXEL_ID) {
    const choice = readConsent();
    if (choice === "yes") loadPixel();
    else if (!choice) {
      const bar = document.createElement("div");
      bar.className = "consent"; bar.setAttribute("role", "dialog"); bar.setAttribute("aria-label", "Mesure publicitaire");
      bar.innerHTML = '<p>Ce site peut utiliser un pixel publicitaire (Meta) pour mesurer l’efficacité de ses annonces. <a href="confidentialite.html">En savoir plus</a></p><div class="consent__btns"><button type="button" class="btn btn--ghost" data-c="no">Refuser</button><button type="button" class="btn btn--sun" data-c="yes">Accepter</button></div>';
      bar.addEventListener("click", (e) => {
        const c = e.target.closest("[data-c]"); if (!c) return;
        saveConsent(c.dataset.c); bar.remove(); if (c.dataset.c === "yes") loadPixel();
      });
      document.body.appendChild(bar);
    }
  }

  /* Paramètres de campagne (UTM) gardés pour la session : formulaire, réservation. */
  const trackingParams = () => {
    const out = {};
    let saved = {};
    try { saved = JSON.parse(sessionStorage.getItem("utm") || "{}"); } catch (_) { /* ignore */ }
    const q = new URLSearchParams(location.search);
    ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"].forEach((k) => {
      const v = q.get(k) || saved[k];
      if (v) out[k] = v;
    });
    try { sessionStorage.setItem("utm", JSON.stringify(out)); } catch (_) { /* ignore */ }
    return out;
  };
  trackingParams();

  /* ---------- Compteurs anonymes (sans cookie ni renseignement personnel) : un seul chemin, /event du Worker ---------- */
  const IS_AUDIT = /Lighthouse|moto g power \(2022\)/i.test(navigator.userAgent); // les audits automatiques ne comptent pas comme des visites
  /* Visite anonyme : jeton aléatoire gardé dans l'onglet seulement (sessionStorage), sans cookie ni donnée personnelle (Loi 25).
     Permet au backstore de relier les pages et projets vus pendant UNE visite, puis au formulaire si la personne l'envoie. */
  const visitId = () => { try { let v = sessionStorage.getItem("sv"); if (!v) { v = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2)).replace(/-/g, "").slice(0, 16); sessionStorage.setItem("sv", v); } return v; } catch (_) { return ""; } };
  const beacon = (name, extra = {}) => {
    if (!EVENT_ENDPOINT || IS_AUDIT) return;
    try {
      const body = JSON.stringify({ event: name, v: visitId(), p: location.pathname.slice(0, 60), ...extra });
      if (!(navigator.sendBeacon && navigator.sendBeacon(EVENT_ENDPOINT, new Blob([body], { type: "text/plain" })))) {
        fetch(EVENT_ENDPOINT, { method: "POST", body, keepalive: true, mode: "cors" }).catch(() => {});
      }
    } catch (_) { /* ignore */ }
  };
  const fired = new Set();
  const once = (key, fn) => { if (fired.has(key)) return; fired.add(key); fn(); };

  /* Visite : un compteur par chargement de page, avec l'appareil et la provenance (listes fermées, aucune donnée personnelle). */
  const refKind = () => {
    const src = (trackingParams().utm_source || "").toLowerCase();
    let host = "";
    try { host = new URL(document.referrer).hostname.toLowerCase(); } catch (_) { /* direct */ }
    const t = `${src} ${host}`;
    if (/instagram/.test(t)) return "instagram";
    if (/facebook|fb\.|meta/.test(t)) return "facebook";
    if (/google/.test(t)) return "google";
    if (/whatsapp|wa\.me/.test(t)) return "whatsapp";
    if (/mail|outlook|gmx|yahoo/.test(t)) return "email";
    return host && host !== location.hostname ? "autre" : "direct";
  };
  once("pageview", () => beacon("pageview", { device: matchMedia("(max-width: 767px)").matches ? "mobile" : "desktop", ref: refKind() }));
  if (CF_BEACON_TOKEN && !IS_AUDIT) addEventListener("load", () => { const c = document.createElement("script"); c.defer = true; c.src = "https://static.cloudflareinsights.com/beacon.min.js"; c.dataset.cfBeacon = JSON.stringify({ token: CF_BEACON_TOKEN, spa: false }); document.head.appendChild(c); }, { once: true });

  /* Profondeur de défilement : 50 % et 90 % de la page, une fois chacun. */
  const checkDepth = () => {
    const pct = ((scrollY + innerHeight) / document.documentElement.scrollHeight) * 100;
    [50, 90].forEach((t) => { if (pct >= t) once(`scroll${t}`, () => { beacon(`scroll_${t}`); pixel("ScrollDepth", newId(), { percent: t }, true); }); });
  };
  addEventListener("scroll", checkDepth, { passive: true });

  /* Projet vu (carte à l'écran) ou ouvert (fiche) : ViewContent avec le nom du projet, une fois par projet; compteurs distincts vu / ouvert. */
  const projectEvent = (id, how) => {
    const p = PROJECTS.find((x) => x.id === id);
    if (!p) return;
    once(`projet-${id}-${how}`, () => beacon(`projet-${id}-${how}`));
    once(`vc-${id}`, () => pixel("ViewContent", newId(), { content_name: p.name, content_category: "Projet immobilier", content_ids: [p.id], content_type: "product" }));
  };
  if ("IntersectionObserver" in window) {
    const seen = new IntersectionObserver((entries) => entries.forEach((en) => {
      if (!en.isIntersecting) return;
      projectEvent(en.target.dataset.open, "vu");
      seen.unobserve(en.target);
    }), { threshold: 0.6 });
    $$(".pcard[data-open]", track).forEach((c) => seen.observe(c));
  }

  /* ---------- Réservation Calendly : fenêtre intégrée pour savoir quand la réservation est CONFIRMÉE ---------- */
  const CALENDLY_RE = /^https:\/\/calendly\.com\//i;
  const CALENDLY_ORIGIN = "https://calendly.com";
  const CALENDLY_ENDPOINT = LEAD_ENDPOINT ? LEAD_ENDPOINT.replace(/\/lead$/, "/calendly") : "";
  let calendlyLoad = null;
  const loadCalendly = () => (calendlyLoad = calendlyLoad || new Promise((resolve, reject) => {
    const css = document.createElement("link"); css.rel = "stylesheet"; css.href = "https://assets.calendly.com/assets/external/widget.css"; document.head.appendChild(css);
    const js = document.createElement("script"); js.src = "https://assets.calendly.com/assets/external/widget.js"; js.async = true;
    js.onload = () => resolve(window.Calendly); js.onerror = () => { calendlyLoad = null; reject(new Error("calendly")); };
    document.head.appendChild(js);
  }));
  const warmCalendly = () => { loadCalendly().catch(() => {}); };
  addEventListener("scroll", () => setTimeout(warmCalendly, 1500), { once: true, passive: true }); // dès que le visiteur défile, la fenêtre de réservation est prête (jamais pendant un audit)
  ["pointerover", "touchstart", "focusin"].forEach((ev) => document.addEventListener(ev, (e) => { if (e.target.closest && e.target.closest('a[href*="calendly.com"]')) warmCalendly(); }, { once: true, passive: true }));
  const calendlyUrl = (href) => {
    try {
      const u = new URL(href);
      const utm = trackingParams();
      Object.keys(utm).forEach((k) => u.searchParams.set(k, utm[k]));
      return u.toString();
    } catch (_) { return href; }
  };
  const openCalendly = (href) => {
    const url = calendlyUrl(href);
    const fallback = () => window.open(href, "_blank", "noopener");
    if (window.Calendly && Calendly.initPopupWidget) return Calendly.initPopupWidget({ url });
    // Pas encore chargé : on attend un instant (jamais plus de 2 s), sinon l'ancien comportement (nouvel onglet).
    Promise.race([loadCalendly(), new Promise((_, no) => setTimeout(no, 2000))]).then((C) => C.initPopupWidget({ url })).catch(fallback);
  };
  addEventListener("message", (e) => {
    if (e.origin !== CALENDLY_ORIGIN || !e.data || typeof e.data !== "object" || e.data.event !== "calendly.event_scheduled") return;
    const pay = e.data.payload || {};
    once(`booked-${pay.event?.uri || Date.now()}`, () => {
      const id = pixel("Schedule"); // réservation confirmée : c'est le seul moment où Schedule part
      beacon("calendly_booked");
      if (CALENDLY_ENDPOINT && !IS_AUDIT) {
        try {
          fetch(CALENDLY_ENDPOINT, { method: "POST", keepalive: true, mode: "cors", body: JSON.stringify({ event_uri: pay.event?.uri || "", invitee_uri: pay.invitee?.uri || "", event_id: id, utm: trackingParams(), page: location.origin + location.pathname }) }).catch(() => {});
        } catch (_) { /* ignore */ }
      }
    });
  });

  /* ---------- Clics suivis (Calendly, WhatsApp, appel, courriel) : un seul écouteur ---------- */
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a) return;
    const h = a.getAttribute("href");
    if (CALENDLY_RE.test(h)) {
      beacon("calendly"); pixel("BookingClick", newId(), {}, true);
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return; // clic modifié : on laisse le navigateur ouvrir l'onglet
      e.preventDefault(); openCalendly(h);
    }
    else if (/wa\.me\//i.test(h)) { beacon("whatsapp"); pixel("Contact"); }
    else if (/^tel:/i.test(h)) { beacon("appel"); pixel("Contact"); }
    else if (/^mailto:/i.test(h)) { beacon("mailto"); pixel("Contact"); }
    /* Documents d'une fiche (PDF, plan, 3D, vidéo) et images de plans : un compteur par type et par projet. */
    if (currentId && a.matches(".dossier__doc, .dossier__planimg")) {
      const kind = a.classList.contains("dossier__planimg") ? "plan" : (a.dataset.doc || "lien").toLowerCase().replace(/[^a-z0-9]/g, "").slice(0, 8) || "lien";
      once(`doc-${kind}-${currentId}-${h}`, () => { beacon(`doc-${kind}-${currentId}`); pixel("DocOpen", newId(), { content_ids: [currentId], content_type: kind }, true); });
    }
  });

  /* ---------- Contact form -> /lead puis WhatsApp ---------- */
  const form = $("#contactForm");
  const formError = $("#formError");
  const showError = (msg, field) => { formError.textContent = msg; formError.hidden = false; field?.focus(); };
  form.addEventListener("input", () => { formError.hidden = true; });
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = new FormData(form);
    const val = (k) => (f.get(k) || "").toString().trim();
    const nom = val("nom"), courriel = val("courriel"), tel = val("tel"), dest = val("destination");
    const message = val("message") || "J'aimerais en savoir plus sur vos projets.";
    if (nom.length < 2) return showError("Entrez votre nom.", form.nom);
    if (!courriel && !tel) return showError("Entrez un courriel ou un téléphone pour que Mathieu puisse vous répondre.", form.courriel);
    if (courriel && !/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(courriel)) return showError("Ce courriel semble incomplet.", form.courriel);
    if (tel && tel.replace(/\D/g, "").length < 7) return showError("Ce numéro de téléphone semble incomplet.", form.tel);
    if (!form.consentement.checked) return showError("Cochez la case de consentement pour envoyer votre demande.", form.consentement);

    const text = `Bonjour Mathieu, c'est ${nom}.\n${message}\nDestination : ${dest}${tel ? `\nTéléphone : ${tel}` : ""}`;
    const wa = `https://wa.me/14188091413?text=${encodeURIComponent(text)}`;
    const submit = form.querySelector("[type=submit]");
    submit.disabled = true;
    const leadEventId = newId();
    const payload = {
      nom, courriel, telephone: tel, message, projet: dest, lang: "fr", consentement: true,
      website: val("website"), utm: trackingParams(), referrer: document.referrer || "", page: location.origin + location.pathname,
      event_id: leadEventId, pixel_consent: readConsent() === "yes", ...metaIds(),
    };
    let ok = false, formToken = "";
    if (LEAD_ENDPOINT) {
      const ctl = new AbortController();
      const timer = setTimeout(() => ctl.abort(), 8000);
      try {
        const r = await fetch(LEAD_ENDPOINT, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(payload), signal: ctl.signal });
        ok = r.ok;
        if (ok) { try { const j = await r.json(); if (j && typeof j.form_token === "string") formToken = j.form_token; } catch (_) { /* réponse sans jeton : comportement habituel */ } }
      } catch (_) { ok = false; }
      clearTimeout(timer);
    }
    submit.disabled = false;
    $("#formWa").href = wa;
    const msg = $("#formReadyMsg");
    let mail = $("#formMail");
    $("#formQual")?.remove();
    if (ok) {
      pixel("Lead", leadEventId);
      msg.textContent = "Votre demande est envoyée à Mathieu. Il vous répond rapidement. Vous pouvez aussi lui écrire tout de suite sur WhatsApp.";
      mail?.remove();
      if (formToken) { // questionnaire de qualification : lien discret dans le message de succès
        const q = document.createElement("p");
        q.id = "formQual"; q.className = "form__qual";
        q.innerHTML = `<a href="/formulaire?t=${encodeURIComponent(formToken)}&l=fr">Aidez Mathieu à mieux vous connaître (2 minutes) <span aria-hidden="true">→</span></a>`;
        msg.after(q);
      }
    } else {
      msg.textContent = "L'envoi automatique n'a pas fonctionné. Écrivez à Mathieu par courriel ou sur WhatsApp, votre message est déjà préparé.";
      if (!mail) { mail = document.createElement("a"); mail.id = "formMail"; mail.className = "btn btn--sun"; mail.textContent = "Envoyer par courriel"; $("#formReady").appendChild(mail); }
      mail.href = `mailto:${FALLBACK_MAIL}?subject=${encodeURIComponent("Projet immobilier au soleil")}&body=${encodeURIComponent(text + (courriel ? `\nCourriel : ${courriel}` : ""))}`;
    }
    $("#formReady").hidden = false;
    $("#formWa").focus();
  });

  /* ---------- Mobile menu ---------- */
  const burger = $("#burger");
  const menu = $("#menu");
  const setMenu = (open) => {
    burger.setAttribute("aria-expanded", String(open));
    burger.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");
    document.body.classList.toggle("menu-open", open);
    if (open) { menu.hidden = false; requestAnimationFrame(() => menu.classList.add("is-open")); lenis?.stop(); }
    else { menu.classList.remove("is-open"); setTimeout(() => { if (!menu.classList.contains("is-open")) menu.hidden = true; }, 700); lenis?.start(); }
  };
  burger.addEventListener("click", () => setMenu(burger.getAttribute("aria-expanded") !== "true"));
  $$("a", menu).forEach((a) => a.addEventListener("click", () => setMenu(false)));
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && menu.classList.contains("is-open")) setMenu(false); });

  /* ---------- Mobile carousel counter ---------- */
  const projCount = $("#projectsCount");
  track.addEventListener("scroll", () => {
    const cards = $$(".pcard", track);
    const w = cards[0].getBoundingClientRect().width + parseFloat(getComputedStyle(track).columnGap || 0);
    const i = Math.min(cards.length, Math.round(track.scrollLeft / w) + 1);
    projCount.textContent = `${String(i).padStart(2, "0")} / ${String(cards.length).padStart(2, "0")}`;
  }, { passive: true });
  projCount.textContent = `01 / ${String($$(".pcard", track).length).padStart(2, "0")}`;

  /* ---------- Manifesto words ---------- */
  const man = $("#manifesto");
  man.innerHTML = man.textContent.split(" ").map((w) => `<span class="w">${w}</span>`).join(" ");

  /* ---------- Nav state ---------- */
  const nav = $("#nav");
  const dock = $("#dock");
  let lastY = 0;
  const onScroll = (y) => {
    nav.classList.toggle("is-solid", y > innerHeight * 0.6);
    nav.classList.toggle("is-hidden", y > lastY && y > innerHeight && !modal.classList.contains("is-open") && !document.body.classList.contains("menu-open"));
    dock.classList.toggle("is-on", y > innerHeight * 0.8 && y < document.documentElement.scrollHeight - innerHeight * 1.6);
    lastY = y;
  };

  /* ---------- Reduced / no-GSAP path ---------- */
  let lenis = null;
  if (reduced || !hasGsap) {
    $("#loader").remove();
    if (reduced) { const v = $("#heroVideo"); v.removeAttribute("autoplay"); v.pause(); }
    document.body.classList.remove("is-loading");
    $$("[data-count]").forEach((el) => (el.textContent = Number(el.dataset.count).toLocaleString("fr-CA")));
    $$(".step").forEach((s) => s.classList.add("is-on"));
    addEventListener("scroll", () => onScroll(scrollY), { passive: true });
    return;
  }

  gsap.registerPlugin(ScrollTrigger);

  const unlock = () => {
    const l = $("#loader");
    if (l) l.remove();
    document.body.classList.remove("is-loading");
    lenis?.start();
  };
  const bailOut = () => {
    try { ScrollTrigger.getAll().forEach((t) => t.kill()); gsap.globalTimeline.clear(); } catch (_) { /* ignore */ }
    $$("[style]").forEach((el) => { if (!el.closest("#modal")) { el.style.opacity = ""; el.style.transform = ""; el.style.clipPath = ""; el.style.translate = ""; el.style.rotate = ""; el.style.scale = ""; } });
    document.documentElement.classList.add("reduced");
    $$(".step").forEach((st) => st.classList.add("is-on"));
    unlock();
  };
  setTimeout(() => { if ($("#loader")) bailOut(); }, 9000);
  try {

  /* ---------- Smooth scroll ---------- */
  if (typeof window.Lenis !== "undefined" && finePointer) {
    lenis = new Lenis({ lerp: 0.09, smoothWheel: true });
    lenis.on("scroll", (e) => { ScrollTrigger.update(); onScroll(e.scroll); });
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    lenis.stop();
    $$('a[href^="#"]').forEach((a) => a.addEventListener("click", (e) => {
      const target = $(a.getAttribute("href"));
      if (!target) return;
      e.preventDefault();
      lenis.scrollTo(target, { offset: 0, duration: 1.6 });
    }));
  } else {
    addEventListener("scroll", () => onScroll(scrollY), { passive: true });
  }

  /* ---------- Preloader → Hero intro ---------- */
  const loaderName = $(".loader__name");
  loaderName.innerHTML = loaderName.textContent.split("").map((c) => `<span>${c === " " ? "&nbsp;" : c}</span>`).join("");
  const count = { v: 0 };
  const intro = gsap.timeline({ defaults: { ease: "expo.out" } });
  intro
    .from(".loader__name span", { yPercent: 110, stagger: 0.035, duration: 1.1 })
    .from(".loader__meta", { opacity: 0, y: 12, duration: .8 }, "-=.7")
    .fromTo(".loader__sun", { yPercent: 40, scale: .7 }, { yPercent: -30, scale: 1, duration: 2.2, ease: "power2.inOut" }, 0)
    .to(count, { v: 100, duration: 2.1, ease: "power2.inOut", onUpdate: () => ($("#loaderCount").textContent = Math.round(count.v)) }, 0)
    .to(".loader__inner", { yPercent: -40, opacity: 0, duration: .8, ease: "power3.in" }, 2.3)
    .to("#loader", { clipPath: "inset(0 0 100% 0)", duration: 1.1, ease: "expo.inOut" }, 2.6)
    .from(".hero__media video", { scale: 1.25, duration: 2.4, ease: "expo.out" }, 2.8)
    .from(".hero__title .line > span", { yPercent: 115, rotate: 3, stagger: .12, duration: 1.4 }, 3.0)
    .from(".hero__kicker, .hero__lead, .hero__ctas > *", { y: 30, opacity: 0, stagger: .08, duration: 1.1 }, 3.3)
    .from(".hero__card", { y: 80, opacity: 0, rotate: 6, duration: 1.4 }, 3.4)
    .from("#nav", { yPercent: -100, opacity: 0, duration: 1 }, 3.3)
    .add(() => { unlock(); ScrollTrigger.refresh(); });

  /* ---------- Hero parallax ---------- */
  gsap.to(".hero__media video", { yPercent: 14, scale: 1.08, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });
  gsap.to(".hero__content", { yPercent: -18, opacity: .2, ease: "none", scrollTrigger: { trigger: ".hero", start: "40% top", end: "bottom top", scrub: true } });
  gsap.to(".hero__card", { yPercent: -60, rotate: -4, ease: "none", scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true } });

  /* ---------- Manifesto word light-up ---------- */
  gsap.to("#manifesto .w", {
    opacity: 1, stagger: 0.08, ease: "none",
    scrollTrigger: { trigger: "#manifesto", start: "top 80%", end: "bottom 45%", scrub: true },
  });
  gsap.from(".sunmark", { rotate: -180, scale: .4, scrollTrigger: { trigger: ".sunmark", start: "top 90%", end: "top 50%", scrub: true } });

  /* ---------- Generic reveals ---------- */
  $$(".h2, .eyebrow, .about__copy p, .pills, .about__sig, .process__intro p, .channel, .form, .stats__foot, .feature__list li, .projects__head p, .manifesto__foot p").forEach((el) => {
    if (el.closest(".hero") || el.closest(".pcard")) return;
    gsap.from(el, { y: 50, opacity: 0, duration: 1.2, ease: "expo.out", scrollTrigger: { trigger: el, start: "top 88%" } });
  });

  /* ---------- Projects: horizontal pin (desktop) ---------- */
  const mm = gsap.matchMedia();
  mm.add("(min-width: 768px)", () => {
    const distance = () => track.scrollWidth - innerWidth;
    const tween = gsap.to(track, {
      x: () => -distance(), ease: "none",
      scrollTrigger: {
        trigger: "#projectsPin", start: "top top+=84", end: () => "+=" + distance(), pin: true, scrub: 1, invalidateOnRefresh: true,
        onUpdate: (self) => gsap.set("#projectsBar", { scaleX: self.progress }),
      },
    });
    projST = tween.scrollTrigger;
    $$(".pcard__media img", track).forEach((img) => {
      gsap.fromTo(img, { xPercent: -8 }, { xPercent: 8, ease: "none", scrollTrigger: { trigger: img.closest(".pcard"), containerAnimation: tween, start: "left right", end: "right left", scrub: true } });
    });
    return () => { projST = null; gsap.set(track, { x: 0 }); };
  });
  mm.add("(max-width: 767px)", () => {
    gsap.from($$(".pcard", track), { x: 120, opacity: 0, stagger: .12, duration: 1.2, ease: "expo.out", scrollTrigger: { trigger: track, start: "top 85%" } });
  });

  /* ---------- Counters ---------- */
  $$("[data-count]").forEach((el) => {
    const o = { v: 0 };
    gsap.to(o, {
      v: +el.dataset.count, duration: 2.2, ease: "power3.out",
      scrollTrigger: { trigger: el, start: "top 85%" },
      onUpdate: () => (el.textContent = Math.round(o.v).toLocaleString("fr-CA")),
    });
  });

  /* ---------- About ---------- */
  gsap.fromTo(".about__frame", { clipPath: "inset(100% 0 0 0 round 28px)" }, { clipPath: "inset(0% 0 0 0 round 28px)", duration: 1.6, ease: "expo.inOut", scrollTrigger: { trigger: ".about__frame", start: "top 80%" } });
  gsap.from(".about__halo", { scale: .3, opacity: 0, ease: "none", scrollTrigger: { trigger: ".about", start: "top bottom", end: "center center", scrub: true } });

  /* ---------- Destinations ---------- */
  $$(".drow").forEach((row, i) => {
    gsap.from(row.querySelector(".drow__name"), { yPercent: 60, opacity: 0, duration: 1.2, ease: "expo.out", scrollTrigger: { trigger: row, start: "top 92%" } });
  });
  if (finePointer) {
    const fx = gsap.quickTo(float, "x", { duration: .6, ease: "power3" });
    const fy = gsap.quickTo(float, "y", { duration: .6, ease: "power3" });
    const imgs = $$("img", float);
    list.addEventListener("mousemove", (e) => { fx(e.clientX + 30); fy(e.clientY - 120); });
    $$(".drow").forEach((row) => row.addEventListener("mouseenter", () => {
      imgs.forEach((im, k) => im.classList.toggle("is-on", k === +row.dataset.i));
      float.classList.add("is-on");
    }));
    list.addEventListener("mouseleave", () => float.classList.remove("is-on"));
  }

  /* ---------- Feature ---------- */
  gsap.fromTo("#featureImg", { scale: 1.3 }, { scale: 1, ease: "none", scrollTrigger: { trigger: ".feature", start: "top bottom", end: "bottom top", scrub: true } });
  gsap.fromTo(".feature__bg", { clipPath: "inset(12% 8% 12% 8% round 40px)" }, { clipPath: "inset(0% 0% 0% 0% round 0px)", ease: "none", scrollTrigger: { trigger: ".feature", start: "top bottom", end: "top top", scrub: true } });

  /* ---------- Process rail ---------- */
  gsap.to("#stepsRail", { scaleY: 1, ease: "none", scrollTrigger: { trigger: "#steps", start: "top 70%", end: "bottom 60%", scrub: true } });
  $$(".step").forEach((s) => ScrollTrigger.create({ trigger: s, start: "top 68%", onEnter: () => s.classList.add("is-on"), onLeaveBack: () => s.classList.remove("is-on") }));

  /* ---------- CTA sun ---------- */
  gsap.to("#ctaSun", { scale: 1.6, ease: "none", scrollTrigger: { trigger: ".cta", start: "top bottom", end: "bottom 60%", scrub: true } });
  gsap.from(".cta__title", { y: 80, opacity: 0, duration: 1.4, ease: "expo.out", scrollTrigger: { trigger: ".cta__title", start: "top 85%" } });

  /* ---------- Footer giant ---------- */
  gsap.from(".footer__giant", { yPercent: 60, ease: "none", scrollTrigger: { trigger: ".footer", start: "top bottom", end: "bottom bottom", scrub: true } });

  /* ---------- Magnetic (curseur personnalisé retiré le 2026-12-02 à la demande de Richard) ---------- */
  if (finePointer) {
    $$(".magnetic").forEach((btn) => {
      const mx = gsap.quickTo(btn, "x", { duration: .5, ease: "elastic.out(1,.4)" });
      const my = gsap.quickTo(btn, "y", { duration: .5, ease: "elastic.out(1,.4)" });
      btn.addEventListener("mousemove", (e) => {
        const r = btn.getBoundingClientRect();
        mx((e.clientX - r.left - r.width / 2) * .3);
        my((e.clientY - r.top - r.height / 2) * .4);
      });
      btn.addEventListener("mouseleave", () => { mx(0); my(0); });
    });
  }

  addEventListener("load", () => ScrollTrigger.refresh());
  } catch (err) {
    bailOut();
  }
};
let booted = false;
const run = () => { if (booted) return; booted = true; boot(); };
requestAnimationFrame(() => setTimeout(run, 0));
setTimeout(run, 1200); // onglet en arrière-plan : rAF ne tourne pas, on démarre quand même
