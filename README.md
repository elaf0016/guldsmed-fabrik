# guldsmed-fabrik

En lille software-fabrik: Jeg skriver en løs idé som et GitHub-issue, et AI-trin i n8n gør den til en tydelig opgave, en coding agent bygger den på sin egen branch, og jeg godkender resultatet, før det kommer på `main`.

Fabrikken bygger hjemmesiden til en guldsmedebutik i mappen [`shop/`](shop/): forside, smykkeoversigt, produktsider, filtrering, sidefod og en chatbot, der svarer på åbningstider, adresse og telefon.

Afsluttende projekt i *AI-agenter og automatisering* (E26).

## Arkitektur

```mermaid
flowchart LR
  GH[("GitHub<br/>issues, labels,<br/>kommentarer, PR'er")]
  N8N["n8n i Docker<br/>4 workflows + AI-trin"]
  OL["Ollama<br/>qwen3:8b"]
  R["Runner<br/>runner/runner.py"]
  AG["Coding agent<br/>i lukket container,<br/>ser kun shop/"]
  P["Proxy<br/>tillader kun modellen"]
  M["AI-modellen<br/>api.anthropic.com"]
  AG --> P --> M
  GH <-- "henter issues hvert 1-2 min,<br/>sætter labels, skriver kommentarer, laver PR" --> N8N
  N8N -- "omskriv opgave" --> OL
  N8N <-- "HTTP: POST /tasks, GET /results<br/>(X-Runner-Token)" --> R
  R -- "starter med opgaven,<br/>30 min grænse" --> AG
  T["Testcontainer<br/>uden netværk"]
  R -- "kører shop/tests/" --> T
  R -- "git push branch issue-N" --> GH
```

| Del | Hvad den gør |
|---|---|
| **GitHub** | Alt, fabrikken ved: et issue er en opgave, labelen er tilstanden, kommentarer er spørgsmål og svar, pull requesten er resultatet |
| **n8n** | Orkestrering. Spørger GitHub med faste mellemrum (GitHub kan ikke kalde n8n på min laptop), kører AI-trinnet, sætter labels og laver pull requests |
| **AI-trin** | Omskriver min løse idé efter [skabelonen](factory/spec-template.md) med [prompten](factory/prompts/refine-prompt.md). Kører lokalt på Ollama (`qwen3:8b`). Rådgiver, godkender aldrig. |
| **Runner** | Et lille Python-program uden eksterne biblioteker. Gør kun det, n8n ikke kan: laver branchen, starter coding agenten, tjekker resultatet og pusher |
| **Coding agent** | Bygger opgaven og slutter med `DONE`, `QUESTION` eller `STUCK` |

## Opgavens vej gennem fabrikken

```mermaid
flowchart TD
  I["Ideas<br/>jeg skriver en løs idé"] -->|n8n henter den| R["Refining<br/>AI-trinnet omskriver"]
  R --> RA["Ready for approval<br/>jeg læser AI'ens version"]
  RA -->|jeg kommenterer| R
  RA -->|jeg godkender| AP["Approved<br/>venter på plads"]
  AP -->|én ad gangen| B["Building<br/>runner + agent på branch issue-N"]
  B -->|agenten spørger| W["Waiting for you<br/>jeg svarer i en kommentar"]
  W -->|n8n ser mit svar| AP
  B -->|fejl, røde tests eller over 30 min| S["Stuck<br/>jeg prøver igen eller lukker"]
  S -->|Approved igen| AP
  S -->|luk issue| D
  B -->|fabrikken laver PR| QA["Your QA<br/>jeg tjekker pull requesten"]
  QA -->|merge| D["Done"]
  QA -->|send tilbage med kommentar| AP
```

| Label | Sættes af | Betyder |
|---|---|---|
| `Ideas` | mig | Ny, løs idé |
| `Refining` | n8n | AI-trinnet arbejder |
| `Ready for approval` | n8n | Jeg skal læse AI'ens opgave og svare eller godkende |
| `Approved` | **kun mig** | Godkendt, venter på at blive bygget |
| `Building` | n8n | Runneren og agenten arbejder |
| `Waiting for you` | n8n | Agenten har et spørgsmål på issue'et |
| `Stuck` | n8n | Agenten fejlede, testene fejlede, eller der gik over 30 minutter |
| `Your QA` | n8n | Der er en pull request, som jeg skal tjekke |
| `Done` | n8n | Pull requesten er merged, eller issue'et er lukket |
| `Flagged` | n8n | Ekstra advarsel sammen med `Your QA`: agenten har ændret eksisterende tests |

Repository'et er offentligt, så alle kan oprette issues og kommentere. Fabrikken tager derfor kun imod issues og kommentarer fra ejerens konto. Fabrikken skriver med samme konto, og dens egne kommentarer starter altid med 🤖, så n8n kan skelne dem fra ejerens svar.

## n8n-workflows

| Fil | Kører | Hvad det gør |
|---|---|---|
| [`1-refine.json`](factory/n8n/1-refine.json) | hvert 2. min | `Ideas` → `Refining` → AI-trin → kommentar → `Ready for approval`. Ser også mine svar på opgaver i `Ready for approval` og sender dem tilbage til `Refining` |
| [`2-start-task.json`](factory/n8n/2-start-task.json) | hvert 2. min | Hvis intet er i `Building`: tager den ældste `Approved`, sender den til runneren og sætter `Building` |
| [`3-track-prs.json`](factory/n8n/3-track-prs.json) | hvert 2. min | Merged PR fra `issue-N` eller lukket issue → `Done` |
| [`4-hent-resultater.json`](factory/n8n/4-hent-resultater.json) | hvert minut | Henter runnerens resultater: `DONE` → laver PR med testresultatet + `Your QA`, `QUESTION` → spørgsmål på issue'et + `Waiting for you`, `STUCK` → `Stuck`. Ser også ejerens svar på `Waiting for you` → `Approved` |

Workflows ligger som JSON i repository'et og importeres i n8n i hånden efter review.

## Sikkerhed og kontrol

| Hvad | Hvordan |
|---|---|
| Kun ejeren godkender | AI-trinnet og agenten kan ikke sætte `Approved`. Svarer ejeren på agentens spørgsmål, fortsætter den allerede godkendte opgave. Intet kommer på `main` uden en merge i hånden. |
| Fremmede kan ikke styre fabrikken | Workflows og runner sorterer issues og kommentarer fra andre konti fra, før AI-trinnet eller agenten ser dem |
| Agenten må kun ændre `shop/` | Står i opgaven, og runneren tjekker selv de ændrede filer og stopper med `STUCK`, hvis noget uden for `shop/` er ændret |
| Agenten må ikke committe, pushe eller lave PR'er | Runneren committer kun `shop/` og pusher. n8n laver pull requesten. |
| Begrænsede værktøjer | Agenten har kun filværktøjer i runnerens arbejdsmappe (`--restricted`): ingen shell og intet internetopslag |
| Én opgave ad gangen | Både workflow 2 og runneren afviser en ny opgave, mens en anden bygges |
| 30 minutters grænse | Runneren stopper agenten og melder `STUCK` |
| Stol ikke på `DONE` | Runneren tjekker, at der er ændringer, og kører selv testene. Ellers `STUCK`. Det rigtige testresultat står i pull requesten. |
| Ny kode kører ikke på maskinen | Testene kører i en container uden netværk og med skrivebeskyttet kode |
| Nedbrud | Runneren gemmer sin tilstand. Stopper den midt i en opgave, melder den `STUCK`, når den starter igen. |
| Runneren kan kun kaldes af n8n | Lytter kun på `127.0.0.1` og kræver headeren `X-Runner-Token` |
| Ingen hemmeligheder i git | GitHub-nøglen ligger i n8n's credentials. Runnerens token og agentens login ligger i `runner/` i filer, der er gitignored. |
| Runnerens egen kopi | Runneren arbejder i `~/fabrik-runner/`, ikke i udviklerens arbejdsmappe |

### Agentens container

Agenten kører i sin egen container ([`runner/sandbox.py`](runner/sandbox.py)) på et Docker-netværk uden adgang til internettet. Den eneste vej ud er [en lille proxy](runner/container/proxy.js), der kun lukker op for `api.anthropic.com`. Kun `shop/` er med derinde: ikke `.git`, GitHub-adgangen, runnerens token eller resten af maskinen. Git kører på maskinen bagefter, så runneren afviser også skjulte `.git`-mapper og links i `shop/`.

**Kendte begrænsninger:** Agentens eget login til modellen ligger i containeren. Mister n8n forbindelsen til GitHub, lige efter den har hentet et resultat, kan en opgave blive stående i `Building` og må sættes til `Approved` i hånden.

## Kørte opgaver

| Issue | Opgave | Måde | Resultat |
|---|---|---|---|
| #1 | Chatbot om åbningstider | Basic A | Done. Agenten spurgte om åbningstiderne. |
| #3 | Smykker med priser | Basic A | Done. Svaret i en kommentar blev brugt af AI-trinnet. |
| #5 | Produktside for hvert smykke | Basic A | Done |
| #6 | Filtrér på kategori og pris | Basic A | Done |
| #7 | Adresse og telefon i chatbotten | Basic A | Første PR afvist i QA ("ring" blev forvekslet med telefon), rettet i anden PR |
| #12 | Sidefod på alle sider | Basic B | Done, 58 sekunder, helt automatisk |
| #13 | Årstal i bunden af forsiden | Basic B | Done, 25 sekunder, helt automatisk |
| #16 | Gør forsiden pænere (bevidst vag) | Basic B | `QUESTION` efter 24 s → svar i en kommentar → `Approved` → `STUCK` (agenten måtte ikke committe) → runneren rettet, så den selv committer → `DONE` efter 98 s |
| #18 | Chatbotten svarer på tak | Basic B + runnerens tjek | Brugt til at teste fejl: `STUCK` med tidsgrænsen sat til 5 s → `STUCK`, fordi runneren blev slået ned undervejs → `DONE` efter 25 s med 8 beståede tests og `Flagged` → sendt tilbage fra QA og rettet på samme branch, nu i containeren: `DONE` efter 16 s |
| #21 | Chatbotten svarer på gaveindpakning | Basic B, kørt helt af mig selv | Idé, godkendelse, test af siden og merge: `DONE` efter 22 s, med ny test |

Agentens afsluttende svar for de fleste kørsler ligger i [`docs/runs/`](docs/runs/).

## Sådan køres fabrikken

Kræver Docker Desktop, Ollama, Python 3 og en coding agent CLI (`claude`) samt `gh` logget ind.

1. **Ollama:** `ollama pull qwen3:8b`
2. **n8n i Docker** på `http://localhost:5678`
3. **Credentials i n8n:**
   - *GitHub account*: GitHub API med et fine-grained token, kun til dette repository (Contents, Issues og Pull requests: read and write)
   - *Ollama (host)*: base URL `http://host.docker.internal:11434`
   - *Runner token*: Header Auth, navn `X-Runner-Token`, værdien fra `runner/.runner-token`
4. **Importér** de fire filer fra [`factory/n8n/`](factory/n8n/), og publicér dem
5. **Giv agenten et login:** kør `claude setup-token`, og gem nøglen i `runner/.claude-token` (gitignored)
6. **Start runneren** i en almindelig terminal og lad den køre. Første gang bygger den agentens container:
   ```
   python runner/runner.py
   ```
7. **Opret et issue** med labelen `Ideas`

Test af runnerens egne regler (stop runneren først): `python -m unittest discover -s runner`

## Mappestruktur

```
factory/
  spec-template.md          opgaveskabelonen
  prompts/refine-prompt.md  prompten til AI-trinnet
  n8n/                      de fire workflows som JSON
runner/
  runner.py                 runneren
  sandbox.py                agentens lukkede container
  container/                Dockerfile og proxy
  test_runner.py            tests af runnerens regler (tidsgrænse, fremmede, nedbrud, container)
docs/runs/                  agentens svar fra hver kørsel
shop/                       det, fabrikken har bygget
  tests/                    tests, som runneren kører før hver pull request
```
