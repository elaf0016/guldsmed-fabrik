const test = require("node:test");
const assert = require("node:assert");
const { svar } = require("../chatbot.js");

const TELEFON = /12 34 56 78/;
const ADRESSE = /Smykkevej 7, 2100 København Ø/;

test("svarer på adresse og telefon", () => {
  assert.match(svar("Hvad er adressen?"), ADRESSE);
  assert.match(svar("Hvor ligger I?"), ADRESSE);
  assert.match(svar("Hvad er jeres telefonnummer?"), TELEFON);
  assert.match(svar("Kan jeg ringe til jer?"), TELEFON);
});

test("forveksler ikke smykket ring med telefon (fejlen fra issue #7)", () => {
  for (const spoergsmaal of ["Hvad koster en ring?", "Har I ringe i guld?", "Hvilke ringe har I?",
    "Hvad er ordrenummeret på min bestilling?"]) {
    assert.doesNotMatch(svar(spoergsmaal), TELEFON, spoergsmaal);
  }
});

test("svarer på spørgsmål om gaveindpakning", () => {
  for (const spoergsmaal of ["Gaveindpakning?", "Pakker I gratis?", "Kan I pakke ind?", "Tilbyder I gaveindpakning?"]) {
    assert.strictEqual(svar(spoergsmaal), "Ja, vi pakker gratis ind.", spoergsmaal);
  }
});

test("svarer på åbningstider", () => {
  assert.match(svar("Hvornår har I åbent på lørdag?"), /10\.00–14\.00/);
  assert.match(svar("Har I åbent søndag?"), /lukket/);
  assert.match(svar("Har I åbent nu?", new Date(2026, 11, 7, 12, 0)), /^Ja/);
  assert.doesNotMatch(svar("Har I åbent nu?", new Date(2026, 11, 7, 20, 0)), /^Ja/);
});
