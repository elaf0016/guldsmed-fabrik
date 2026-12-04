# Kørsel via runneren: issue #16 (2026-12-04T15:16:03)

| | |
|---|---|
| Branch | `issue-16` |
| Resultat | **QUESTION** |
| Tid | 24 sekunder |
| Commits lavet af runneren | 0 |
| Ændrede filer | ingen |
| Startet af | runneren (Basic B), ikke i hånden |

## Agentens afsluttende svar

Jeg har ikke ændret nogen filer. Opgaven lader de afgørende designvalg stå åbne, og ejeren har ikke svaret på dem endnu. Selve AI-trinnet skriver under "Åbne spørgsmål": *"Hvordan skal forsiden se ud (farver, typografi, layout)?"* og *"Vil du have billeder eller ikoner til at understøtte designet?"*. Der er ingen kommentar fra ejeren, kun Fabrikkens statusbesked. Acceptkriterierne kræver "afbildninger, farver og typografi, der understøtter brandet", og det er netop det, spørgsmålene handler om. Derfor gætter jeg ikke.

Mit forslag, så du bare kan svare "ja" eller rette det til:

1. **Farver:** Vi beholder den nuværende palet: mørk antracit `#2b2b2b`, guld `#b8912f`/`#e8c66a` og cremet baggrund `#fbf8f2`. Guldet bruges mere bevidst, fx som tynde guldlinjer og -rammer, og der kommer mere luft omkring indholdet.
2. **Typografi:** Overskrifterne får en elegant serif-skrift med store bogstaver og ekstra afstand mellem bogstaverne. Vi bruger kun skrifttyper, der allerede findes på computeren (Georgia og lignende). Der hentes ikke webfonte som Google Fonts udefra. Er det i orden, eller må vi gerne hente en webfont?
3. **Layout:** Øverst kommer et stort velkomstfelt med butikkens navn, et kort slogan og en knap: "Se vores smykker". Derunder kommer en kort sektion om butikken med tre punkter: håndlavet, guld og sølv, og personlig rådgivning. Smykkerne vises som kort i et gitter i stedet for den nuværende liste. Filteret skal stadig virke præcis som i dag.
4. **Billeder/ikoner:** Der findes ingen billedfiler i `shop/`. Vil du:
   - a) levere rigtige produktbilleder (hvilke filer, og hvor ligger de?),
   - b) have, at jeg tegner enkle, stregtegnede ikoner (ring, halskæde, ørering) direkte i HTML (SVG), eller
   - c) helt undvære billeder og kun bruge farver og typografi?
5. **Andre sider:** Produktsiderne bruger samme `style.css`. Jeg vil sørge for, at ændringerne kun rammer forsiden. Det er sådan, jeg forstår "Skal IKKE med". Er det rigtigt?

QUESTION
