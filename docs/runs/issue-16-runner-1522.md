# Kørsel via runneren: issue #16 (2026-12-04T15:22:02)

| | |
|---|---|
| Branch | `issue-16` |
| Resultat | **DONE** |
| Tid | 98 sekunder |
| Commits lavet af runneren | 1 |
| Ændrede filer | `shop/index.html`, `shop/style.css` |
| Startet af | runneren (Basic B), ikke i hånden |

## Agentens afsluttende svar

Jeg har bygget forsiden om efter dine svar, men jeg har ikke set den i en browser. Miljøet afviste kommandoen til et skærmbillede. Jeg har kun tjekket koden: Id'erne, som filteret bruger, er der stadig, og kun `shop/index.html` og `shop/style.css` er ændret. Det sidste forsøgs ændringer lå ikke længere i arbejdsmappen, så jeg byggede forfra.

## Opsummering til pull requesten

**Forsiden har fået et mere eksklusivt design (#16)**

Jeg har fulgt ejerens svar: den nuværende palet, kun skrifttyper der findes på computeren (ingen webfonte), det foreslåede layout, stregtegnede SVG-ikoner og ændringer kun på forsiden.

- **Velkomstfelt:** "Guldsmeden" står stort i guld med store bogstaver og ekstra afstand mellem bogstaverne. Under navnet kommer en tynd guldlinje, sloganet i kursiv og knappen "Se vores smykker", som hopper ned til smykkerne. Feltet har en dobbelt guldramme på den mørke antracitbaggrund.
- **Velkomst og tre kendetegn:** Teksten om chatbotten står der stadig. Derunder er der tre kort med ikoner: Håndlavet, Guld og sølv og Personlig rådgivning.
- **Smykker som kort i et gitter:** Hvert smykke vises som et kort med et ikon for ring, halskæde eller ørering, navnet og prisen i guld. Kortet løfter sig lidt, når man holder musen over det.
- **Typografi:** Overskrifter og filterfelter står i serif (Georgia) med store bogstaver og ekstra afstand mellem bogstaverne.
- **Ikoner:** De er tegnet som SVG direkte i `index.html`. Der er ingen billedfiler, webfonte eller nye biblioteker.
- **Filteret virker som i dag:** Det bruger de samme id'er, den samme struktur og de samme `data-pris`-attributter. `filter.js` er ikke ændret.
- **Kun forsiden ændres:** `<body>` på forsiden har fået klassen `forside`, og alle nye stilarter i `style.css` gælder kun den. Produktsiderne ser ud som før.
- Hvis man har slået animationer fra på sin computer, bevæger kortene og knappen sig ikke.

Ikke afprøvet: Ingen har endnu set designet eller afprøvet filteret i en browser.

DONE
