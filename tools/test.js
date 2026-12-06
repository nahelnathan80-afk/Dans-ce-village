// Test de bout en bout : node tools/test.js
// - ouvre index.html (ordi + téléphone tactile), vérifie l'absence d'erreurs console
// - joue tout l'épisode 1 en mode accéléré, en répondant à chaque type d'interaction (avec des erreurs volontaires)
// - vérifie la voix off studio (lecture audio simulée, + décodage réel d'un extrait) et la voix du navigateur (speechSynthesis simulé), la sauvegarde localStorage et la reprise
const { chromium, devices } = require("playwright");
const path = require("path");
const URL = "file://" + path.join(__dirname, "..", "index.html");
let failures = 0;
const ok = (cond, msg) => { console.log((cond ? "  ✅ " : "  ❌ ") + msg); if (!cond) failures++; };

// Répond à l'interaction affichée. wrong=true → répond faux exprès.
async function answer(p, wrong, touch) {
  const click = async sel => { const el = p.locator(sel).first(); if (touch) await el.tap(); else await el.click(); };
  const type = await p.evaluate(() => { const t = document.querySelector("#panel .iab, #panel .qh:last-child"); return t ? true : false; });
  const host = "#panel";
  // détecte le composant visible le plus profond
  const kind = await p.evaluate(() => {
    const P = document.querySelector("#panel");
    if (P.querySelector(".vfb .opt:not([disabled])")) return "vf";
    if (P.querySelector(".dossier")) return "judge";
    if (P.querySelector(".sit")) return "choice";
    if (P.querySelector(".doc .seg:not([disabled])")) return "error";
    if (P.querySelector(".match")) return "match";
    if (P.querySelector(".pool")) return "dnd";
    if (P.querySelector(".ord")) return "order";
    if (P.querySelector(".opts .opt:not([disabled])")) return "qcm";
    return null;
  });
  const data = await p.evaluate(() => { const A = window.__app, s = A.EPISODES[A.E.ep].scenes[A.E.i]; return s; });
  if (kind === "vf") {
    const txt = await p.locator(`${host} .q`).last().innerText();
    const all = data.type === "boss" ? data.qs.flatMap(q => q.items || []) : (data.items || []);
    const it = all.find(i => txt.includes(i.t.slice(0, 25)));
    const good = it ? it.a : true;
    await click(`${host} .vfb .${(wrong ? !good : good) ? "v" : "f"}`);
  } else if (kind === "qcm" || kind === "judge" || kind === "choice") {
    const opts = await p.locator(`${host} .opts .opt`).allInnerTexts();
    const qs = data.type === "boss" ? data.qs : [data];
    let goodIdx = 0;
    for (const q of qs) {
      if (q.opts && q.a != null && opts.some(o => o.includes(q.opts[q.a].slice(0, 20)))) goodIdx = opts.findIndex(o => o.includes(q.opts[q.a].slice(0, 20)));
      if (q.verdicts) goodIdx = q.verdicts.findIndex(v => v.ok);
      if (q.opts && q.opts[0] && q.opts[0].best !== undefined) goodIdx = q.opts.findIndex(v => v.best);
    }
    const idx = wrong ? (goodIdx + 1) % opts.length : goodIdx;
    await click(`${host} .opts .opt >> nth=${idx}`);
  } else if (kind === "error") {
    const segs = await p.locator(`${host} .doc .seg`).allInnerTexts();
    const qs = data.type === "boss" ? data.qs.filter(q => q.segs) : [data];
    let badIdx = 0; for (const q of qs) { const b = q.segs.find(s => s.bad); const k = segs.findIndex(t => t.includes(b.t.slice(0, 25))); if (k >= 0) badIdx = k; }
    await click(`${host} .doc .seg >> nth=${wrong ? (badIdx + 1) % segs.length : badIdx}`);
  } else if (kind === "match") {
    const pairs = data.pairs; const R = await p.locator(`${host} .R .mi`).allInnerTexts();
    for (let i = 0; i < pairs.length; i++) {
      await click(`${host} .L .mi >> nth=${i}`);
      let j = R.findIndex(t => t.includes(pairs[i].r.slice(0, 20)));
      if (wrong && i < 2) j = R.findIndex(t => t.includes(pairs[1 - i].r.slice(0, 20)));
      await click(`${host} .R .mi >> nth=${j}`);
    }
    await click(`${host} .val`);
  } else if (kind === "dnd") {
    for (let n = 0; n < data.items.length; n++) {
      const chip = p.locator(`${host} .pool .chip`).first(); const t = await chip.innerText();
      const it = data.items.find(i => t.includes(i.t.slice(0, 20)));
      let bin = it.b; if (wrong && n === 0) bin = data.bins.find(b => b.id !== it.b).id;
      if (!touch && n % 2 === 0) { // glisser à la souris
        const tgt = p.locator(`${host} .bin[data-bin="${bin}"]`);
        const a = await chip.boundingBox(), b = await tgt.boundingBox();
        await p.mouse.move(a.x + a.width / 2, a.y + a.height / 2); await p.mouse.down();
        await p.mouse.move(a.x + 30, a.y + 30, {steps: 4}); await p.mouse.move(b.x + b.width / 2, b.y + b.height / 2, {steps: 8}); await p.mouse.up();
      } else { await click(`${host} .pool .chip >> nth=0`); await click(`${host} .bin[data-bin="${bin}"] .bh`); }
    }
    await click(`${host} .val`);
  } else return false;
  await p.waitForSelector(`${host} .fb .nx`, {timeout: 4000});
  await click(`${host} .fb .nx`);
  return kind;
}

async function run(label, ctxOpts, touch) {
  console.log(`\n▶ ${label}`);
  const browser = await chromium.launch();
  const ctx = await browser.newContext(ctxOpts);
  // speechSynthesis simulé : déclenche start / boundary / end, et compte les utterances
  await ctx.addInitScript(() => {
    window.__spoken = [];
    const fake = { speaking:false, pending:false, paused:false, _t:[],
      getVoices(){ return [{name:"Test Français Natural", lang:"fr-FR"}, {name:"Other", lang:"en-US"}]; },
      speak(u){ window.__spoken.push(u.text); this.speaking = true; const me = this;
        this._t.push(setTimeout(() => { u.onstart && u.onstart(); u.onboundary && u.onboundary({name:"word", charIndex: Math.floor(u.text.length/2)}); }, 10));
        this._t.push(setTimeout(() => { me.speaking = false; u.onend && u.onend(); }, 60)); },
      cancel(){ this._t.forEach(clearTimeout); this._t = []; this.speaking = false; }, pause(){}, resume(){},
      addEventListener(){}, };
    Object.defineProperty(window, "speechSynthesis", {value: fake});
    window.SpeechSynthesisUtterance = function (t) { this.text = t; };
    // voix studio simulée : chaque extrait « dure » 60 ms (sauf le son muet de déverrouillage iOS)
    window.__played = [];
    const P = HTMLMediaElement.prototype;
    P.play = function () { const me = this; clearTimeout(me.__t);
      if (me.src.length > 3000) { window.__played.push(me.src.length); me.__t = setTimeout(() => { me.onended && me.onended(); }, 60); }
      return Promise.resolve(); };
    P.pause = function () { clearTimeout(this.__t); };
  });
  const p = await ctx.newPage();
  const errs = []; p.on("pageerror", e => errs.push(e.message)); p.on("console", m => { if (m.type() === "error") errs.push(m.text()); });
  await p.goto(URL);
  ok(await p.locator("#hStart").isVisible(), "écran d'accueil affiché");
  if (touch) await p.locator("#hStart").tap(); else await p.locator("#hStart").click();
  await p.waitForTimeout(400);
  ok(await p.evaluate(() => window.__played.length > 0 && window.__spoken.length === 0), "la voix studio parle (extrait audio lu, pas la voix robot du navigateur)");
  ok(await p.evaluate(() => document.querySelectorAll("#subs .w").length > 5), "sous-titres mot à mot affichés");
  // la voix simulée finit chaque phrase en 60 ms : la vidéo doit avancer toute seule jusqu'à la 1re interaction
  await p.waitForSelector("#panel:not([hidden])", {timeout: 15000});
  ok(true, "la vidéo s'enchaîne seule et se met en pause sur la 1re interaction");
  ok(await p.evaluate(() => !!JSON.parse(localStorage.getItem("droitEnSerie.v1")).seen["e1-02"]), "progression sauvegardée dans localStorage");

  const seen = []; let wrongBudget = 3, guard = 0;
  while (guard++ < 1500) {
    await p.waitForTimeout(150);
    const state = await p.evaluate(() => { const A = window.__app; const P = document.querySelector("#panel"); return {i:A.E.i, ia:A.E.ia, end:!!P.querySelector("#eHome"), panel:!P.hidden, revanche:[...P.querySelectorAll("button")].some(b => /Revanche/.test(b.textContent))}; });
    if (state.end) break;
    if (state.revanche) { const b = p.locator("#panel button", {hasText: "Revanche"}); touch ? await b.tap() : await b.click(); seen.push("revanche"); continue; }
    if (state.panel) {
      const cont = p.locator("#panel .summary button.main, #panel .summary .act button.btn.main");
      if (await cont.count() && await cont.first().isVisible() && !(await p.locator("#panel .fb").count())) { touch ? await cont.first().tap() : await cont.first().click(); continue; }
      const wrong = wrongBudget > 0 && Math.random() < 0.35; if (wrong) wrongBudget--;
      const k = await answer(p, wrong, touch); if (k) seen.push(k + (wrong ? "✗" : ""));
      else await p.waitForTimeout(300);
    } else await p.waitForTimeout(200);
  }
  console.log("   interactions jouées : " + seen.join(", "));
  for (const t of ["qcm", "vf", "dnd", "judge", "match", "error", "choice"]) ok(seen.some(s => s.startsWith(t)), `interaction « ${t} » jouée sans accroc`);
  ok(await p.locator("#eHome").isVisible(), "écran de fin d'épisode atteint");
  const st = await p.evaluate(() => JSON.parse(localStorage.getItem("droitEnSerie.v1")));
  ok(st.xp > 0, `XP gagnés : ${st.xp}`); ok(st.badges.includes("b-e1"), "badge « Apprenti·e juriste » obtenu");
  ok(st.cards.length === 5, `cartes du classeur : ${st.cards.length}/5`);
  // classeur
  await (touch ? p.locator("#eBook").tap() : p.locator("#eBook").click());
  ok((await p.locator("#drBody .mcard:not(.locked)").count()) === 5, "le classeur affiche les 5 cartes");
  await (touch ? p.locator("#drClose").tap() : p.locator("#drClose").click());
  // reprise après rechargement
  await p.evaluate(() => { const s = JSON.parse(localStorage.getItem("droitEnSerie.v1")); s.i = 8; localStorage.setItem("droitEnSerie.v1", JSON.stringify(s)); });
  await p.reload();
  ok(await p.locator("#hResume").isVisible(), "après rechargement : bouton « Reprendre » → " + (await p.locator("#hResume").innerText()));
  ok((await p.locator("#hXp").innerText()) === String(st.xp), "XP conservés après rechargement");
  await (touch ? p.locator("#hResume").tap() : p.locator("#hResume").click());
  await p.waitForTimeout(300);
  ok(await p.evaluate(() => window.__app.E.i === 8), "reprise à la bonne scène");
  // pause / vitesse / voix coupée
  await p.evaluate(() => window.__app.pause());
  ok((await p.locator("#bPlay").innerText()) === "▶", "pause fonctionne");
  await p.selectOption("#speed", "1.5");
  await (touch ? p.locator("#bVoice").tap() : p.locator("#bVoice").click());
  const before = await p.evaluate(() => window.__spoken.length + window.__played.length);
  await (touch ? p.locator("#bPlay").tap() : p.locator("#bPlay").click());
  await p.waitForTimeout(1500);
  ok(await p.evaluate(b => window.__spoken.length + window.__played.length === b, before), "voix coupée : mode lecture (aucune parole), la vidéo avance quand même");
  // voix du navigateur (réglage « Type de voix ») : speechSynthesis prend le relais
  await (touch ? p.locator("#bVoice").tap() : p.locator("#bVoice").click());
  await p.evaluate(() => { window.__app.S().settings.engine = "browser"; window.__app.goto(0, 3, true); });
  await p.waitForTimeout(800);
  ok(await p.evaluate(() => window.__spoken.length > 0), "voix du navigateur en secours : « " + (await p.evaluate(() => window.__spoken[0] || "")).slice(0, 50) + "… »");
  await p.evaluate(() => { window.__app.pause(); window.__app.S().settings.engine = "studio"; });
  // débordements horizontaux (mobile)
  const overflow = await p.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  ok(overflow <= 1, "pas de défilement horizontal (débordement " + overflow + " px)");
  ok(errs.length === 0, "aucune erreur dans la console" + (errs.length ? " : " + errs.join(" | ") : ""));
  await browser.close();
}

// décodage RÉEL d'un extrait studio (sans simulation) : le MP3 embarqué doit être lisible par le navigateur
async function realAudio() {
  console.log("\n▶ Fichiers voix studio");
  const browser = await chromium.launch(); const p = await browser.newPage();
  await p.goto(URL);
  const r = await p.evaluate(() => new Promise(res => { const V = window.__app.VOIX, ks = Object.keys(V), c = V[ks[Math.floor(ks.length / 2)]];
    const a = new Audio(); a.onloadedmetadata = () => res({n: ks.length, d: a.duration, want: c[1]}); a.onerror = () => res({n: ks.length, err: a.error && a.error.code}); a.src = c[0]; }));
  ok(r.n > 90, `${r.n} extraits studio chargés`);
  ok(!r.err && Math.abs(r.d - r.want) < 0.3, `un extrait MP3 se décode (${r.d && r.d.toFixed(2)} s, attendu ${r.want} s)`);
  await browser.close();
}

(async () => {
  await realAudio();
  await run("Ordinateur 1280×800 (souris)", {viewport: {width: 1280, height: 800}}, false);
  await run("Téléphone (iPhone 13, tactile)", Object.assign({}, devices["iPhone 13"]), true);
  console.log(failures ? `\n❌ ${failures} échec(s)` : "\n✅ Tous les tests passent");
  process.exitCode = failures ? 1 : 0;
})();
