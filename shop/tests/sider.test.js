const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");

const SHOP = path.join(__dirname, "..");
const laes = (fil) => fs.readFileSync(path.join(SHOP, fil), "utf8");
const forside = laes("index.html");
const sider = ["index.html", ...fs.readdirSync(path.join(SHOP, "produkter"))
  .filter((f) => f.endsWith(".html")).map((f) => `produkter/${f}`)];

test("alle lokale links og filer på siderne findes", () => {
  for (const side of sider) {
    for (const [, sti] of laes(side).matchAll(/(?:href|src)="([^"#]+)[^"]*"/g)) {
      if (/^(https?:|mailto:|tel:|data:)/.test(sti)) continue;
      assert.ok(fs.existsSync(path.join(SHOP, path.dirname(side), sti)), `${side} peger på ${sti}`);
    }
  }
});

test("prisen på forsiden passer med filteret og produktsiden", () => {
  const smykker = [...forside.matchAll(/<li[^>]*data-pris="(\d+)"[\s\S]*?<\/li>/g)];
  assert.ok(smykker.length > 0, "ingen smykker på forsiden");
  for (const [html, pris] of smykker) {
    const vist = pris.replace(/\B(?=(\d{3})+$)/g, ".") + " kr.";
    assert.ok(html.includes(vist), `forsiden viser ikke ${vist}`);
    assert.ok(laes(html.match(/href="(produkter\/[^"]+)"/)[1]).includes(vist), `produktsiden viser ikke ${vist}`);
  }
});

test("alle sider har præcis én sidefod med kontaktoplysninger", () => {
  for (const side of sider) {
    const html = laes(side);
    assert.strictEqual(html.match(/<footer/g)?.length, 1, side);
    assert.ok(html.includes("Nørrebrogade 57, 2200 København N"), side);
    assert.ok(html.includes("35 35 21 61"), side);
  }
});

test("opdigtede smykker er markeret som eksempler på alle sider", () => {
  for (const side of sider) assert.ok(laes(side).includes("er eksempler"), side);
});

test("åbningstiderne på siderne passer med chatbotten", () => {
  const { AABNINGSTIDER } = require("../chatbot.js");
  const tid = (dag) => (AABNINGSTIDER[dag] ? `${AABNINGSTIDER[dag].aabner}–${AABNINGSTIDER[dag].lukker}` : "lukket");
  for (const dag of [2, 3, 4]) assert.strictEqual(tid(dag), tid(1), "man–tors skrives samlet på siderne");
  for (const side of sider) {
    assert.ok(laes(side).includes(`Man–tors ${tid(1)}, fre ${tid(5)}, lør ${tid(6)}, søn ${tid(0)}`), side);
  }
  for (const linje of [`Mandag–torsdag ${tid(1)}`, `Fredag ${tid(5)}`, `Lørdag ${tid(6)}`, `Søndag ${tid(0)}`]) {
    assert.ok(forside.includes(linje), linje);
  }
});
