const test = require("node:test");
const assert = require("node:assert");
const { svar } = require("../chatbot.js");

const TELEFON = /35 35 21 61/;
const ADRESSE = /Nørrebrogade 57, 2200 København N/;

// Opdigtede tider, så logikken kan testes, før butikkens rigtige tider er skrevet ind
const DAG = { aabner: "10.00", lukker: "17.30" };
const UGE = [null, DAG, DAG, DAG, DAG, DAG, { aabner: "10.00", lukker: "14.00" }];
const MANDAG_KL_12 = new Date(2026, 11, 7, 12, 0);

test("svarer på adresse og telefon", () => {
  assert.match(svar("Hvad er adressen?"), ADRESSE);
  assert.match(svar("Hvor ligger I?"), ADRESSE);
  assert.match(svar("Hvad er jeres telefonnummer?"), TELEFON);
  assert.match(svar("Kan jeg ringe til jer?"), TELEFON);
});

test("forveksler ikke smykket ring med telefon (fejlen fra issue #7)", () => {
  for (const spoergsmaal of ["Hvad koster en ring?", "Har I ringe i guld?", "Hvilke ringe har I?",
    "Hvad er ordrenummeret på min bestilling?"]) {
    assert.match(svar(spoergsmaal), /^Beklager/, spoergsmaal);
  }
});

test("svarer på spørgsmål om gaveindpakning", () => {
  for (const spoergsmaal of ["Gaveindpakning?", "Pakker I gratis?", "Kan I pakke ind?", "Tilbyder I gaveindpakning?"]) {
    assert.strictEqual(svar(spoergsmaal), "Spørg butikken om gaveindpakning på 35 35 21 61.", spoergsmaal);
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
  assert.match(svar("Hvornår har I åbent på lørdag? Mange tak!", MANDAG_KL_12, UGE), /10\.00–14\.00/);
  for (const besked of ["nej tak", "Har I en taktmåler?", "Hvad koster en ring?"]) {
    assert.match(svar(besked), /^Beklager/, besked);
  }
});

test("svarer på åbningstider, når de er skrevet ind", () => {
  assert.match(svar("Hvornår har I åbent på lørdag?", MANDAG_KL_12, UGE), /10\.00–14\.00/);
  assert.match(svar("Har I åbent søndag?", MANDAG_KL_12, UGE), /lukket/);
  assert.match(svar("Har I åbent nu?", MANDAG_KL_12, UGE), /^Ja/);
  assert.match(svar("Har I åbent nu?", new Date(2026, 11, 7, 20, 0), UGE), /^Vi har lukket/);
  assert.strictEqual(svar("Hvad er jeres åbningstider?", MANDAG_KL_12, UGE).split("\n").length, 7);
});

test("finder ikke på åbningstider, når de ikke er kendt", () => {
  for (const spoergsmaal of ["Hvad er jeres åbningstider?", "Har I åbent nu?", "Har I åbent søndag?"]) {
    const tekst = svar(spoergsmaal, MANDAG_KL_12, null);
    assert.match(tekst, TELEFON, spoergsmaal);
    assert.doesNotMatch(tekst, /\d\d\.\d\d/, spoergsmaal);
  }
});
