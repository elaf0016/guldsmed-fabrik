// Chatbot der svarer på spørgsmål om butikkens åbningstider, adresse og telefonnummer.

// Butikkens kontaktoplysninger. Ret adresse og telefon her – det er det eneste sted, de står.
const KONTAKT = {
  adresse: "Smykkevej 7, 2100 København Ø",
  telefon: "12 34 56 78",
};

const SVAR_ADRESSE = `Du finder os på ${KONTAKT.adresse}.`;
const SVAR_TELEFON = `Du kan ringe til os på ${KONTAKT.telefon}.`;

const ADRESSE_ORD =
  /adresse|\bligger\b|beliggenhed|hvor (er|finder|bor) (i|jer|butikken|man)|finde (jer|butikken)|vejen til/;
// "ring"/"ringe" er også et smykke, så de tæller kun som telefon, når de bruges som
// udsagnsord: "ringe til", "ring op", "kan jeg ringe?" osv. – ikke "Har I ringe i guld?".
// "nummer" tæller kun alene (ikke fx "ordrenummer") og ikke når der spørges om en ordre.
const TELEFON_ORD = new RegExp(
  [
    "telefon",
    "\\btlf",
    "\\bring(e|er)? (til|op)\\b",
    "\\b(kan|må|skal|vil|bør|kunne|skulle|ville|gerne) (jeg |man |vi |i )?ringe\\b",
  ].join("|")
);
const NUMMER_ORD = /\bnummer(et)?\b/;
const ORDRE_ORD = /ordre|bestilling|pakke|forsendelse|sporing|faktura|vare/;
const KONTAKT_ORD = /kontakt/;

// Ret åbningstiderne her – det er det eneste sted, de står.
// Index følger JavaScripts Date.getDay(): 0 = søndag, 1 = mandag, ... 6 = lørdag.
const AABNINGSTIDER = [
  null, // søndag: lukket
  { aabner: "10.00", lukker: "17.30" }, // mandag
  { aabner: "10.00", lukker: "17.30" }, // tirsdag
  { aabner: "10.00", lukker: "17.30" }, // onsdag
  { aabner: "10.00", lukker: "17.30" }, // torsdag
  { aabner: "10.00", lukker: "17.30" }, // fredag
  { aabner: "10.00", lukker: "14.00" }, // lørdag
];

const DAGE = ["søndag", "mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag"];

const OVERSIGT =
  "Vores åbningstider er:\n" +
  "Mandag–fredag: 10.00–17.30\n" +
  "Lørdag: 10.00–14.00\n" +
  "Søndag: lukket";

const AFSLAG =
  "Beklager, jeg kan kun svare på spørgsmål om vores åbningstider, adresse og telefonnummer. " +
  "Kontakt butikken direkte, hvis du har andre spørgsmål.";

const AABNINGS_ORD =
  /åbn|åben|aaben|åbent|lukke|lukket|lukker|tider|hvornår|klokken|\bkl\b|i dag|idag|i morgen|imorgen|\bnu\b|weekend|hverdag/;

const HILSEN = /^(hej|hejsa|hey|hallo|goddag|godmorgen|god morgen|halløj)\b/;

// Hele beskeden skal være en tak (gerne med tegn eller emoji efter), så fx
// "Hvornår har I åbent? Tak" stadig får svar på spørgsmålet, og "nej tak" ikke tæller med.
const TAK = /^((mange|tusind)\s+)?tak(\s+for\s+hjælp(en)?)?[^\p{L}\p{N}]*$/u;
const SVAR_TAK = "Selv tak! Skriv endelig, hvis du har flere spørgsmål.";

function stort(tekst) {
  return tekst.charAt(0).toUpperCase() + tekst.slice(1);
}

function svarForDag(dag) {
  const tider = AABNINGSTIDER[dag];
  if (!tider) return `${stort(DAGE[dag])} har vi lukket.`;
  return `${stort(DAGE[dag])} har vi åbent ${tider.aabner}–${tider.lukker}.`;
}

function tilMinutter(kl) {
  const [t, m] = kl.split(".").map(Number);
  return t * 60 + m;
}

function svarNu(nu) {
  const dag = nu.getDay();
  const tider = AABNINGSTIDER[dag];
  const minutter = nu.getHours() * 60 + nu.getMinutes();
  if (tider && minutter >= tilMinutter(tider.aabner) && minutter < tilMinutter(tider.lukker)) {
    return `Ja, vi har åbent nu. I dag lukker vi kl. ${tider.lukker}.`;
  }
  if (tider && minutter < tilMinutter(tider.aabner)) {
    return `Vi har lukket lige nu, men åbner i dag kl. ${tider.aabner}.`;
  }
  return "Vi har lukket lige nu. " + svarForDag(naesteAabneDag(dag));
}

function naesteAabneDag(dag) {
  for (let i = 1; i <= 7; i++) {
    const d = (dag + i) % 7;
    if (AABNINGSTIDER[d]) return d;
  }
  return dag;
}

/**
 * Returnerer chatbotens svar (på dansk) på et spørgsmål.
 * @param {string} spoergsmaal
 * @param {Date} [nu] - tidspunktet "nu" (kan sættes i tests)
 */
function svar(spoergsmaal, nu = new Date()) {
  const tekst = (spoergsmaal || "").toLowerCase().trim();
  if (!tekst) return "Skriv et spørgsmål om vores åbningstider, adresse eller telefonnummer, så svarer jeg gerne.";
  if (TAK.test(tekst)) return SVAR_TAK;

  const omAdresse = ADRESSE_ORD.test(tekst);
  const omTelefon = TELEFON_ORD.test(tekst) || (NUMMER_ORD.test(tekst) && !ORDRE_ORD.test(tekst));
  if (omAdresse || omTelefon || KONTAKT_ORD.test(tekst)) {
    const dele = [];
    if (omAdresse || !omTelefon) dele.push(SVAR_ADRESSE);
    if (omTelefon || !omAdresse) dele.push(SVAR_TELEFON);
    return dele.join(" ");
  }

  const naevnteDage = DAGE.map((navn, i) => (tekst.includes(navn) ? i : -1)).filter((i) => i >= 0);
  const omAabning = AABNINGS_ORD.test(tekst) || naevnteDage.length > 0;

  if (!omAabning) {
    if (HILSEN.test(tekst)) {
      return "Hej! Jeg kan svare på spørgsmål om vores åbningstider, adresse og telefonnummer. Spørg fx: \"Hvad er adressen?\"";
    }
    return AFSLAG;
  }

  if (naevnteDage.length > 0) {
    return naevnteDage.map(svarForDag).join(" ");
  }
  if (/\bnu\b/.test(tekst)) {
    return svarNu(nu);
  }
  if (/i morgen|imorgen/.test(tekst)) {
    return "I morgen er det " + DAGE[(nu.getDay() + 1) % 7] + ". " + svarForDag((nu.getDay() + 1) % 7);
  }
  if (/i dag|idag/.test(tekst)) {
    return "I dag er det " + DAGE[nu.getDay()] + ". " + svarForDag(nu.getDay());
  }
  if (/weekend/.test(tekst)) {
    return svarForDag(6) + " " + svarForDag(0);
  }
  if (/hverdag/.test(tekst)) {
    return "Mandag–fredag har vi åbent 10.00–17.30.";
  }
  return OVERSIGT;
}

// Gør funktionen tilgængelig for tests i Node uden at påvirke browseren.
if (typeof module !== "undefined" && module.exports) {
  module.exports = { svar };
}

// Kobl chatbotten til siden, når den kører i en browser.
if (typeof document !== "undefined") {
  document.addEventListener("DOMContentLoaded", () => {
    const knap = document.getElementById("chat-knap");
    const vindue = document.getElementById("chat-vindue");
    const luk = document.getElementById("chat-luk");
    const form = document.getElementById("chat-form");
    const input = document.getElementById("chat-input");
    const beskeder = document.getElementById("chat-beskeder");

    function tilfoej(tekst, afsender) {
      const p = document.createElement("p");
      p.className = "besked " + afsender;
      p.textContent = tekst;
      beskeder.appendChild(p);
      beskeder.scrollTop = beskeder.scrollHeight;
    }

    function aaben(vis) {
      vindue.hidden = !vis;
      knap.setAttribute("aria-expanded", String(vis));
      if (vis) input.focus();
    }

    knap.addEventListener("click", () => aaben(vindue.hidden));
    luk.addEventListener("click", () => aaben(false));

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const spoergsmaal = input.value.trim();
      if (!spoergsmaal) return;
      tilfoej(spoergsmaal, "bruger");
      tilfoej(svar(spoergsmaal), "bot");
      input.value = "";
    });

    tilfoej("Hej! Spørg mig om vores åbningstider, adresse eller telefonnummer.", "bot");
  });
}
