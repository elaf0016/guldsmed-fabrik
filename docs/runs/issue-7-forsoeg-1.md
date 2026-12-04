# Kørsel: #7 Chatbotten kan svare på adresse og telefon (forsøg 1)

| | |
|---|---|
| Branch | `issue-7` |
| Resultat | DONE, men afvist i QA |
| Pull request | PR #10 (lukket i QA: "ring" blev forvekslet med telefon) |
| Tidsgrænse | 30 minutter |
| Tilladelser | læse/skrive filer, `gh issue view`, `git add shop/`, `git commit`, `git push`, `gh pr create` |

## Agentens afsluttende svar

Chatbotten svarer nu på spørgsmål om adresse og telefonnummer. Jeg har lavet pull request #10: https://github.com/elaf0016/guldsmed-fabrik/pull/10

Jeg har ikke kørt nogen test, fordi `node` krævede godkendelse. Jeg har kun gennemgået koden. Prøv selv de tre spørgsmål nedenfor i chatbotten.

**Hvad jeg har lavet (kun filer i `shop/`):**
- **`shop/chatbot.js`:**
  - Adresse og telefon står samlet ét sted, i `KONTAKT` øverst i filen, så de er nemme at rette.
  - Spørgsmål som "Hvad er adressen?" og "Hvor ligger I?" får svaret "Du finder os på Smykkevej 7, 2100 København Ø."
  - Spørgsmål som "Hvad er telefonnummeret?" og "Kan jeg ringe til jer?" får svaret "Du kan ringe til os på 12 34 56 78."
  - Et spørgsmål om "kontakt" giver begge svar.
  - Svarene om åbningstider virker som før.
- **`shop/index.html`:** Teksterne til chatknappen, chatvinduet og velkomsten nævner nu også adresse og telefon.

**Acceptkriterier (tjekket i koden):**
- ✅ Spørger man om adressen, kommer det præcise svar fra opgaven.
- ✅ Spørger man om telefonnummeret, kommer det præcise svar fra opgaven.
- ✅ Chatbotten svarer, når man skriver et spørgsmål, fx "Hvad er adressen?".

**Test selv:**
- Skriv "Hvad er adressen?" og tjek, at adressen vises.
- Skriv "Hvad er telefonnummeret?" og tjek, at telefonnummeret vises.
- Skriv "Hvornår har I åbent på lørdag?" og tjek, at åbningstiden stadig vises.

**Fejl i PR-beskrivelsen:** Der står `\"` i stedet for `"`. Jeg kunne ikke rette det, fordi kommandoen krævede godkendelse. Du kan rette det på GitHub.

DONE
