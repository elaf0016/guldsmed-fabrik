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

const SELV_TAK = "Selv tak! Skriv endelig, hvis du har flere spørgsmål.";

test("svarer, når kunden siger tak (issue #18)", () => {
  for (const besked of ["tak", "mange tak", "tusind tak", "Tak!", "Mange tak.", " TUSIND TAK ", "tak 😊"]) {
    assert.strictEqual(svar(besked), SELV_TAK, besked);
  }
});

test("svarer på 'tak for hjælpen' og 'tak for hjælp'", () => {
  for (const besked of ["tak for hjælpen", "tak for hjælp", "Tak for hjælpen!", "Mange tak for hjælp", "tusind tak for hjælpen 😊"]) {
    assert.strictEqual(svar(besked), SELV_TAK, besked);
  }
  assert.match(svar("Nej tak for hjælpen, hvad er adressen?"), ADRESSE);
});

test("tak i en anden besked ændrer ikke svaret", () => {
  assert.match(svar("Hvad er adressen? Tak"), ADRESSE);
  assert.match(svar("Tak, og hvad er jeres telefonnummer?"), TELEFON);
  assert.match(svar("Hvornår har I åbent på lørdag? Mange tak!"), /10\.00–14\.00/);
  for (const besked of ["nej tak", "Har I en taktmåler?", "Hvad koster en ring?"]) {
    assert.match(svar(besked), /^Beklager/, besked);
  }
});

test("svarer på åbningstider", () => {
  assert.match(svar("Hvornår har I åbent på lørdag?"), /10\.00–14\.00/);
  assert.match(svar("Har I åbent søndag?"), /lukket/);
  assert.match(svar("Har I åbent nu?", new Date(2026, 11, 7, 12, 0)), /^Ja/);
  assert.doesNotMatch(svar("Har I åbent nu?", new Date(2026, 11, 7, 20, 0)), /^Ja/);
});
