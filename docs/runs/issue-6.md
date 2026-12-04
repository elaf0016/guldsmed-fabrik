# Kørsel: #6 Filtrér smykker på kategori og pris

| | |
|---|---|
| Branch | `issue-6` |
| Resultat | DONE |
| Pull request | PR #9 (merged) |
| Tidsgrænse | 30 minutter |
| Tilladelser | læse/skrive filer, `gh issue view`, `git add shop/`, `git commit`, `git push`, `gh pr create` |

## Agentens afsluttende svar

Filteret på forsiden er bygget, og pull requesten er oprettet: https://github.com/elaf0016/guldsmed-fabrik/pull/9 (den indeholder "Closes #6"). Jeg har ikke åbnet siden i en browser. Jeg har kun gennemgået logikken med smykkernes priser.

**Ændringer (kun i `shop/`):**
- **`index.html`:** to dropdowns, **Kategori** (Alle, Ringe, Halskæder, Øreringe) og **Pris** (Alle priser, Under 1.000 kr., 1.000–3.000 kr., Over 3.000 kr.). Hvert smykke har nu sin pris som tal, så den kan sammenlignes, og der er tilføjet teksten "Ingen smykker matcher dit valg.".
- **`filter.js` (ny):** filtrerer med det samme, når man vælger noget, uden at siden genindlæses. En kategori uden matchende smykker skjules helt, også overskriften. Hvis intet passer, vises beskeden.
- **`style.css`:** styling af dropdowns og beskeden.

Der er ikke brugt nye biblioteker.

**Acceptkriterierne:**
- To dropdowns, en til kategori og en til pris: opfyldt.
- Kun de relevante smykker vises: fx Halskæder + Over 3.000 kr. viser kun Pansersnoet guldhalskæde.
- Ringe + 1.000–3.000 kr. matcher ingen smykker og viser derfor "Ingen smykker matcher dit valg.".

Jeg valgte selv, at 1.000 og 3.000 kr. hører med i "1.000–3.000 kr.". Det ændrer ikke noget i dag, fordi ingen af smykkerne koster præcis 1.000 eller 3.000 kr.

DONE
