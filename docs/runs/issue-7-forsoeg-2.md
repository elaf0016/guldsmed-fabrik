# Kørsel: #7 Chatbotten kan svare på adresse og telefon (forsøg 2, efter QA)

| | |
|---|---|
| Branch | `issue-7` |
| Resultat | DONE |
| Pull request | PR #11 (merged) |
| Tidsgrænse | 30 minutter |
| Tilladelser | læse/skrive filer, `gh issue view`, `git add shop/`, `git commit`, `git push`, `gh pr create` |

## Agentens afsluttende svar

Jeg har rettet fejlen fra QA og lavet en ny pull request: https://github.com/elaf0016/guldsmed-fabrik/pull/11 (commit `e55dcc0` på `issue-7`, kun `shop/chatbot.js` er ændret).

**Fejlen:** Chatbotten svarede med telefonnummeret, så snart et spørgsmål indeholdt "ring", "ringe" eller "nummer" – også når det handlede om smykker eller en ordre.

**Rettelsen:**
- "ring"/"ringe" giver nu kun telefonnummeret, når ordet bruges om at ringe op: "ringe til", "ring op", "kan jeg ringe" og lignende.
- "nummer" giver kun telefonnummeret, når det står alene som ord, fx "Hvad er jeres nummer?". Det gælder ikke "ordrenummeret", og heller ikke når spørgsmålet handler om en ordre eller bestilling.
- "telefon", "telefonnummer" og "tlf" virker som før. Svarene om adresse, kontakt og åbningstider er ikke ændret.

**Afprøvning:** Jeg har ikke kørt nogen test. Det kræver din godkendelse at køre `node`, så jeg har i stedet gennemgået alle QA-eksemplerne og acceptkriterierne i hånden mod den nye kode. Efter den gennemgang giver de fire forkerte eksempler ikke længere telefonnummeret. "Kan jeg ringe til jer?", "Hvad er jeres telefonnummer?" og "tlf" giver stadig "Du kan ringe til os på 12 34 56 78."

Jeg har skrevet et lille testscript med alle eksemplerne. Hvis du vil køre det, er kommandoen:
`node <midlertidig mappe>\t.js C:\Users\elaf2\Documents\guldsmed-fabrik\shop\chatbot.js`

**Værd at vide:** Spørgsmål om ringe som smykke, fx "Hvad koster en ring?", får nu standardsvaret om, at chatbotten kun kan svare på åbningstider, adresse og telefonnummer. Det passer med opgaven, hvor chatbotten ikke skal svare på andet.

DONE
