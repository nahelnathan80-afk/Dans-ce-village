// Liste toutes les phrases à enregistrer (voix off + interactions), par fichier voix/<id>.js
// Usage : node tools/list-units.js > units.json
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto("file://" + path.join(__dirname, "..", "index.html"));
  const out = await p.evaluate(() => {
    const A = window.__app, r = {commun: A.speechUnits("commun")};
    A.EPISODES.forEach((ep, i) => { if (!ep.soon) r[ep.id] = A.speechUnits(i); });
    return r;
  });
  process.stdout.write(JSON.stringify(out, null, 1)); await b.close();
})();
