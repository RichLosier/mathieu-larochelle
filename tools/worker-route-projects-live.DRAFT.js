// BROUILLON — NON DÉPLOYÉ. À fusionner dans sunset-meta-worker après le GO de Richard.
// Prérequis : binding KV `FEED` + secret `FEED_ADMIN_TOKEN` + cron "0 */6 * * *" dans wrangler.toml.
const ALTER = { "sun-garden": "sun-garden", "moon-garden-2": "moon-garden-2", "ac-residences": "ac-residences-by-marriott-cap-cana" };
const CORS = (origin) => ({ "access-control-allow-origin": origin || "*", "cache-control": "public, max-age=300, stale-while-revalidate=86400", "content-type": "application/json; charset=utf-8" });

export async function handleProjectsLive(req, env) {
  const url = new URL(req.url);
  if (req.method === "GET") {                       // GET /projects-live.json : lu par le site (repli statique si erreur)
    const body = await env.FEED.get("projects-live");
    if (!body) return new Response("{}", { status: 404, headers: CORS() });
    return new Response(body, { headers: CORS(req.headers.get("origin")) });
  }
  if (req.method === "PUT" && url.pathname === "/projects-live.json") {   // poussée par la routine Ryan (box)
    if (req.headers.get("authorization") !== `Bearer ${env.FEED_ADMIN_TOKEN}`) return new Response("forbidden", { status: 403 });
    const next = await req.json();
    const err = validate(next);
    if (err) return new Response(JSON.stringify({ error: err }), { status: 422 });
    const prev = JSON.parse((await env.FEED.get("projects-live")) || "null");
    if (prev) await env.FEED.put(`projects-live@${prev.updated_at}`, JSON.stringify(prev), { expirationTtl: 60 * 60 * 24 * 30 }); // historique 30 j = rollback
    await env.FEED.put("projects-live", JSON.stringify(next));
    return new Response(JSON.stringify({ ok: true }), { headers: CORS() });
  }
  return new Response("method not allowed", { status: 405 });
}

// Cron : rafraîchit seulement les fourchettes de prix publiques AlterEstate; un écart > 15 % ou un prix nul = pas d'écriture, alerte.
export async function refreshFromAlterEstate(env) {
  const feed = JSON.parse((await env.FEED.get("projects-live")) || "null");
  if (!feed) return;
  let changed = false; const alerts = [];
  for (const p of feed.projects) {
    const slug = ALTER[p.id]; if (!slug) continue;
    const html = (await (await fetch(`https://brokers.alterestate.com/disponibilidad/${slug}`)).text()).replace(/\\"/g, '"');
    const m = html.match(/"project_values":(\{[^}]+\})/); if (!m) { alerts.push(`${p.id}: payload introuvable`); continue; }
    const v = JSON.parse(m[1]); const lo = Math.round(v.min_sale || 0);
    if (!lo || Math.abs(lo - p.price_from_usd) / p.price_from_usd > 0.15) { alerts.push(`${p.id}: ${p.price_from_usd} -> ${lo} (à valider)`); continue; }
    if (lo !== p.price_from_usd) { p.price_from_usd = lo; changed = true; }
  }
  if (changed) { feed.updated_at = new Date().toISOString(); await env.FEED.put("projects-live", JSON.stringify(feed)); }
  if (alerts.length) await env.FEED.put("projects-live-alerts", JSON.stringify({ at: new Date().toISOString(), alerts }));
}

function validate(f) {
  if (!f || f.version !== 2 || !Array.isArray(f.projects) || !f.projects.length) return "structure";
  for (const p of f.projects) {
    if (!p.id || !(p.price_from_usd > 0) || !Array.isArray(p.units)) return `projet ${p.id || "?"}`;
    for (const d of p.documents || []) if (!/^https:\/\//.test(d.url)) return `lien ${p.id}`;
  }
  return null;
}
