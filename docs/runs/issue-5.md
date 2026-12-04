# Kørsel: #5 Produktside for hvert smykke

| | |
|---|---|
| Branch | `issue-5` |
| Resultat | DONE |
| Pull request | PR #8 (merged) |
| Tidsgrænse | 30 minutter |
| Tilladelser | læse/skrive filer, `gh issue view`, `git add shop/`, `git commit`, `git push`, `gh pr create` |

## Agentens afsluttende svar

Hvert af de 6 smykker på forsiden kan nu klikkes og åbner sin egen produktside. Jeg har ikke åbnet siderne i en browser, men alle seks links peger på filer, der findes.

**Pull request:** https://github.com/elaf0016/guldsmed-fabrik/pull/8 (indeholder "Closes #5")

- **Produktsiderne** ligger i `shop/produkter/`, én fil pr. smykke. Hver side viser navn og pris i samme format som forsiden (fx "4.995 kr."), kategori, materiale, en beskrivelse på 2–3 sætninger og linket "Tilbage til oversigten".
- **Materiale og beskrivelse** har jeg selv fundet på, så de passer til navnene, fx "14 karat guld" og "Sterlingsølv med ferskvandsperler".
- **Forsiden** (`shop/index.html`): Hvert smykke i oversigten er nu et link til sin produktside.
- **Udseende** (`shop/style.css`): Jeg har tilføjet styling til links og produktsider i samme stil som resten af siden.

Kategorien står i ental ("Ring", "Halskæde", "Øreringe"), som du skrev i din kommentar. Jeg har kun ændret filer i `shop/`, der er ingen nye biblioteker, og al tekst er på dansk.

**Acceptkriterier:**
- ✅ Der vises en ny side, når man klikker på et smykke.
- ✅ Siden viser navn, pris, kategori, materiale og beskrivelse.
- ✅ Teksten er på dansk.

DONE
