// Génère SCRIPT.md (voix off complète) et VERIFICATION.md (durées + types d'interaction)
// à partir des données de index.html — source unique, aucune copie à la main.
// Usage : node tools/build-docs.js
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");

const ROOT = path.join(__dirname, "..");
const MAX_PASSIVE = 90;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto("file://" + path.join(ROOT, "index.html"));
  const data = await page.evaluate(() => {
    const A = window.__app;
    return A.EPISODES.map(ep => ({
      id: ep.id, num: ep.num, season: ep.season, title: ep.title, chapter: ep.chapter, soon: !!ep.soon,
      badge: ep.badge, boss: ep.boss,
      scenes: ep.scenes.map(s => Object.assign({}, s, { dur: A.sceneDur(s) }))
    }));
  });
  await browser.close();

  const IA = new Set(["qcm", "vf", "dnd", "judge", "order", "match", "error", "choice", "boss"]);
  const TN = { qcm: "QCM", vf: "Vrai/Faux chrono", dnd: "Glisser-déposer", judge: "Tu es le juge", order: "Remets dans l'ordre",
    match: "Associe", error: "Trouve l'erreur", choice: "Choix narratif", boss: "Mini-boss", narr: "Narration", card: "Carte à retenir" };
  const NAMES = { plume: "Plume", lea: "Léa", karim: "Karim", agent: "L'agent", client: "Le client", juge: "La juge" };
  const fmt = s => { s = Math.round(s); return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); };
  const clean = t => String(t).replace(/\*\*(.+?)\*\*/g, "**$1**");

  /* ---------------- SCRIPT.md ---------------- */
  let md = "# Droit en Série — script complet de la voix off\n\n";
  md += "> Généré automatiquement depuis `index.html` (`node tools/build-docs.js`). Tout le contenu juridique vient du cours (DroitGea.pdf et Chapitre 9).\n\n";
  for (const ep of data) {
    md += `## ${ep.season === 3 ? "Final" : "Saison " + ep.season} · Épisode ${ep.num} — ${ep.title}\n*${ep.chapter}*\n\n`;
    if (ep.soon) { md += "_Épisode en cours de tournage._\n\n"; continue; }
    ep.scenes.forEach((s, i) => {
      const head = `### ${i + 1}. ${s.title || (s.card && "Carte : " + s.card.t) || ""}`;
      if (s.type === "narr") {
        md += `${head}\n*${s.kind === "hook" ? "🎣 Accroche · " : s.kind === "cliff" ? "🎬 Cliffhanger · " : ""}Narration · ~${Math.round(s.dur)} s*\n\n`;
        s.lines.forEach(l => { md += `- **${NAMES[l.who] || l.who} :** ${l.t}\n`; });
        md += "\n";
      } else if (s.type === "card") {
        md += `${head}\n*🃏 Carte à retenir*\n\n> **${s.card.t}**  \n> 📖 ${clean(s.card.def)}  \n> 💡 ${clean(s.card.ex)}  \n> 📌 ${clean(s.card.art)}\n\n`;
      } else {
        md += `${head}\n*🎮 ${TN[s.type]}*\n\n` + iaMd(s) + "\n";
      }
    });
  }
  function iaMd(q) {
    let o = "";
    if (q.type === "qcm") { o += `**${q.q}**\n\n` + q.opts.map((t, k) => `- ${k === q.a ? "✅" : "▫️"} ${t}`).join("\n") + `\n\n💬 ${clean(q.ex)}\n`; }
    if (q.type === "vf") o += q.items.map(it => `- **${it.a ? "VRAI" : "FAUX"}** — ${it.t}  \n  💬 ${clean(it.ex)}`).join("\n") + "\n";
    if (q.type === "judge") o += `📁 ${q.facts.map(f => f).join(" ")}\n\n**${q.q}**\n\n` + q.verdicts.map(v => `- ${v.ok ? "✅" : "▫️"} ${v.t}`).join("\n") + `\n\n📜 **Solution :** ${clean(q.sol)}\n`;
    if (q.type === "choice") o += `🎬 ${q.sit}\n\n` + q.opts.map(v => `- ${v.best ? "✅" : "▫️"} ${v.t}  \n  ➡️ ${v.out}`).join("\n") + `\n\n💬 ${clean(q.lesson)}\n`;
    if (q.type === "error") o += `${q.intro}\n\n` + q.segs.map(sg => `- ${sg.bad ? "❌" : "✔️"} ${sg.t}${sg.bad ? "  \n  ✏️ " + sg.fix : ""}`).join("\n") + (q.ex ? `\n\n💬 ${clean(q.ex)}` : "") + "\n";
    if (q.type === "match") o += `${q.q || ""}\n\n| Élément | Correspondance |\n|---|---|\n` + q.pairs.map(p => `| ${p.l} | ${p.r} |`).join("\n") + `\n\n💬 ${clean(q.ex || "")}\n`;
    if (q.type === "dnd") { o += `${q.q}\n\n`; q.bins.forEach(b => { o += `- **${b.l}** : ` + q.items.filter(it => it.b === b.id).map(it => `${it.t} (${it.w})`).join(" · ") + "\n"; }); o += `\n💬 ${clean(q.ex)}\n`; }
    if (q.type === "order") o += `${q.q}\n\n` + q.items.map((it, k) => `${k + 1}. ${it.t}${it.s ? " — " + it.s : ""}`).join("\n") + `\n\n💬 ${clean(q.ex || "")}\n`;
    if (q.type === "boss") q.qs.forEach((sq, k) => { o += `**Question ${k + 1} · ${TN[sq.type]}**\n\n` + iaMd(sq) + "\n"; });
    return o;
  }
  fs.writeFileSync(path.join(ROOT, "SCRIPT.md"), md);

  /* ---------------- VERIFICATION.md ---------------- */
  let v = "# Tableau de vérification\n\n";
  v += `> Généré par \`node tools/build-docs.js\`. Durées estimées à la vitesse 1× (voix off à ~15 caractères/s ; durée d'interaction = temps de jeu moyen estimé).\n`;
  v += `> Règles contrôlées : **aucune séquence passive > ${MAX_PASSIVE} s** et **jamais deux interactions consécutives du même type**.\n\n`;
  let problems = [];
  for (const ep of data) {
    if (ep.soon) continue;
    v += `## Épisode ${ep.num} — ${ep.title}\n\n| # | Scène | Type | Durée | Passif cumulé | Contrôle |\n|---|---|---|---|---|---|\n`;
    let passive = 0, lastIA = null, total = 0, narr = 0, maxPassive = 0;
    ep.scenes.forEach((s, i) => {
      const isIA = IA.has(s.type); total += s.dur;
      let check = "✅";
      if (isIA) {
        if (lastIA === s.type) { check = "❌ même type que l'interaction précédente"; problems.push(`${ep.id} scène ${i + 1}: deux ${s.type} d'affilée`); }
        v += `| ${i + 1} | ${s.title} | 🎮 **${TN[s.type]}** | ~${fmt(s.dur)} | — (remis à 0) | ${check} |\n`;
        lastIA = s.type; passive = 0;
      } else {
        passive += s.dur; narr += s.dur; maxPassive = Math.max(maxPassive, passive);
        if (passive > MAX_PASSIVE) { check = `❌ > ${MAX_PASSIVE} s`; problems.push(`${ep.id} scène ${i + 1}: ${Math.round(passive)} s passives`); }
        v += `| ${i + 1} | ${s.title || (s.card && "Carte : " + s.card.t)} | ${s.type === "card" ? "🃏 Carte" : "🎬 " + (s.kind === "hook" ? "Accroche" : s.kind === "cliff" ? "Cliffhanger" : "Narration")} | ${Math.round(s.dur)} s | ${Math.round(passive)} s | ${check} |\n`;
      }
    });
    const nIA = ep.scenes.filter(s => IA.has(s.type)).length;
    v += `\n**Bilan :** durée totale estimée **${fmt(total)}** (dont ${fmt(narr)} de vidéo et ${fmt(total - narr)} d'interactions) · ${nIA} interactions · plus longue séquence passive : **${Math.round(maxPassive)} s**.\n`;
    v += `Ordre des interactions : ${ep.scenes.filter(s => IA.has(s.type)).map(s => TN[s.type]).join(" → ")}\n\n`;
  }
  v += problems.length ? `## ❌ Problèmes\n\n${problems.map(p => "- " + p).join("\n")}\n` : "## ✅ Toutes les règles sont respectées.\n";
  fs.writeFileSync(path.join(ROOT, "VERIFICATION.md"), v);
  console.log(v.split("\n").filter(l => l.startsWith("**Bilan") || l.startsWith("## ") || l.startsWith("Ordre") || l.startsWith("- ")).join("\n"));
  process.exitCode = problems.length ? 1 : 0;
})();
