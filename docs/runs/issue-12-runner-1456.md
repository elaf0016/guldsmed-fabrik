# Kørsel via runneren: issue #12 (2026-12-04T14:56:03)

| | |
|---|---|
| Branch | `issue-12` |
| Resultat | **DONE** |
| Tid | 58 sekunder |
| Commits lavet af runneren | 1 |
| Ændrede filer | ingen |
| Startet af | runneren (Basic B), ikke i hånden |

## Agentens afsluttende svar

Sidefoden er udvidet med adresse, åbningstider og telefonnummer på forsiden og alle seks produktsider. Ændringerne er committet på `issue-12` (commit `f7b2baf`) og ikke pushet. Kun filer i `shop/` er ændret, og der er ingen nye biblioteker. Jeg har tjekket, at hver side har præcis én sidefod, men har ikke åbnet siderne i en browser.

**Opsummering til pull requesten**

- **Forsiden (`shop/index.html`):** Den eksisterende sidefod er udvidet med adresse, åbningstider og telefon. "© 2026 Guldsmeden" er beholdt og står øverst, og der er ikke lavet en sidefod nummer to.
- **De seks produktsider (`shop/produkter/*.html`):** De havde ingen sidefod, så de har fået den samme sidefod lige efter `<main>`.
- **`shop/style.css`:** Klassen `.sidefod-info` giver lidt luft mellem linjerne. Resten af sidefodens udseende følger den eksisterende `.sidefod`.
- **Oplysningerne er de samme som i `shop/chatbot.js`:**
  - Adresse: Smykkevej 7, 2100 København Ø
  - Åbningstider: Man–fre 10.00–17.30, lør 10.00–14.00, søn lukket
  - Telefon: 12 34 56 78 (uden +45)
- Der er ingen links eller sociale medier i sidefoden.

DONE
