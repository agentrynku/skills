# Agent Rynku skills: Warsaw Stock Exchange (GPW) for AI agents

Agent skills for working with Warsaw Stock Exchange (GPW) data: quotes, ESPI/EBI
announcements, quarterly results, dividends and the earnings calendar, through the
[Agent Rynku](https://agentrynku.pl/?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme)
MCP server. Works with Claude Code and any agent that reads `SKILL.md` files.

[Polski opis poniżej](#po-polsku).

## Skills

| Skill | What it does |
| --- | --- |
| [`agent-rynku-mcp`](plugins/agent-rynku/skills/agent-rynku-mcp/SKILL.md) | Teaches your agent to use the Agent Rynku MCP server: which tools work without an account, which need the user's account and scopes, limits, how to read the answers and how to handle a limit error. Example flows: today's news about a company, portfolio review after quarterly results, earnings calendar, comparing ratios. |
| [`gpw-investing-agent`](plugins/agent-rynku/skills/gpw-investing-agent/SKILL.md) | An AI agent for stock investing on GPW, step by step: a strategy card for the investing plan, the analyst role (you place every order yourself), a testable investment thesis, a thesis review after a report, an order ladder (tranche plan) and thesis monitoring. Includes a [strategy card template](plugins/agent-rynku/skills/gpw-investing-agent/templates/strategy-card.md). |
| [`skaner-sesji-gpw`](plugins/agent-rynku/skills/skaner-sesji-gpw/SKILL.md) (beta) | Checks selected price moves and issuer filings. Try “Show strong GPW moves this session and check for relevant ESPI filings.” Sign in to use the scanner. Intraday quotes are delayed by approximately 15 minutes, and results cover selected companies. |
| [`skaner-fundamentalny-gpw`](plugins/agent-rynku/skills/skaner-fundamentalny-gpw/SKILL.md) | Screens for revenue and EBITDA growth, market capitalisation and signs of improvement after a loss. Verifies margins and available valuation metrics on a shortlist. Try “Find GPW companies with revenue up at least 15% and EBITDA up 20% year on year, below PLN 500 million market cap.” Sign in for screening. Some forecasts depend on account entitlements. |
| [`przeglad-watchlisty-gpw`](plugins/agent-rynku/skills/przeglad-watchlisty-gpw/SKILL.md) | Daily or weekly review of your watched or held GPW companies: material filings, upcoming reports and selected price moves. Try “What important news did I miss on my watchlist since Friday?” Sign in to read your own list. |
| [`analiza-wynikow-gpw`](plugins/agent-rynku/skills/analiza-wynikow-gpw/SKILL.md) | Reviews published results, comparable financial metrics and, where supported, earlier expectations and price moves around the report. Try “Review XTB's latest earnings. What improved and what deteriorated?” |
| [`analiza-spolki-gpw`](plugins/agent-rynku/skills/analiza-spolki-gpw/SKILL.md) | A profile of a named GPW company, including its business, results, available valuation data and risks. Try “Analyse Dino Polska and tell me what to check in its next report.” Public data is available without an account. |
| [`skaner-dywidendowy-gpw`](plugins/agent-rynku/skills/skaner-dywidendowy-gpw/SKILL.md) | Screens dividend candidates and checks dividend history, resolutions, dates and profit coverage where available. Try “Find three GPW companies for dividend research.” Sign in for screening; named companies can be checked with public data. |

The data is for information. Investment decisions belong to the user. The skills are
educational and are not investment advice.

## Install in Claude Code

```
/plugin marketplace add agentrynku/skills
/plugin install agent-rynku@agentrynku
```

The plugin connects the Agent Rynku MCP server (`https://agentrynku.pl/api/mcp`) for
you. Public GPW data works without an account. For scanners, portfolio, alerts, theses and other
personal tools, sign in with your Agent Rynku account when Claude asks.
Data tools use MCP units: FREE has 30 per day, up to 300 per month, paid PRO has 10,000 per month, and the PRO trial has 300 per day. `get_mcp_usage` shows what is left and costs nothing. Broad scans cost 10 units.
Public calls have a separate daily limit. See usage and prepaid data access at
https://agentrynku.pl/usage.
Instructions for Claude, ChatGPT, Cursor and other clients:
https://agentrynku.pl/mcp?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme


The optional Agent Rynku companion tool sends your request and selected account context, which may include recent chat history and portfolio information, to another AI model that generates a separate answer. Depending on the service configuration, this is OpenAI GPT-6 Luna or Anthropic Claude Sonnet 5. Use this tool only when you want a separately generated answer. Market data can be retrieved through the dedicated data tools.

## Use the skills in other agents

Each skill is a plain Markdown file. Copy its folder into your agent's skills directory if
it supports the `SKILL.md` format, or paste the content into the system prompt or project
instructions. Then connect the MCP server in your client's settings.

## Po polsku

Skille dla agentów AI, którzy pracują na danych o spółkach z GPW: notowaniach,
komunikatach ESPI/EBI, wynikach kwartalnych, dywidendach i kalendarzu wyników, przez
serwer MCP [Agenta Rynku](https://agentrynku.pl/mcp?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme).

- **`agent-rynku-mcp`** uczy agenta korzystać z MCP Agenta Rynku: które narzędzia działają
  bez konta, które wymagają konta i zgody na zakres, jakie są limity, jak czytać odpowiedzi (brak danych to
  nie zero) i co zrobić, gdy limit się wyczerpie.
- **`gpw-investing-agent`** to agent AI na giełdzie krok po kroku: karta strategii przed
  analizą planu inwestowania, agent jako analityk (zlecenia składasz sam), sprawdzalna teza inwestycyjna, przegląd tezy po
  raporcie, drabinka zleceń i kontrola tezy. Na podstawie wpisu
  [Jak używać agenta AI na giełdzie](https://agentrynku.pl/blog/jak-uzywac-agenta-ai-na-gieldzie?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme).
- **[`skaner-sesji-gpw`](plugins/agent-rynku/skills/skaner-sesji-gpw/SKILL.md)** (beta).
  „Pokaż mocne ruchy tej sesji i sprawdź, czy spółki opublikowały istotne ESPI”.
  Wymaga zalogowania. Notowania są opóźnione o około 15 minut, a wynik obejmuje wybrane spółki.
- **[`skaner-fundamentalny-gpw`](plugins/agent-rynku/skills/skaner-fundamentalny-gpw/SKILL.md)**.
  „Znajdź spółki z przychodami +15% r/r, EBITDA +20% r/r i kapitalizacją do 500 mln zł”.
  Przesiew po tych kryteriach, poprawa po stracie oraz weryfikacja marż i dostępnych miar wyceny wybranych spółek. Przesiew wymaga zalogowania, a dostęp do części prognoz zależy od uprawnień konta.
- **[`przeglad-watchlisty-gpw`](plugins/agent-rynku/skills/przeglad-watchlisty-gpw/SKILL.md)**.
  „Co ważnego wydarzyło się na mojej watchliście od piątku?” Odprawa dzienna lub tygodniowa, obejmująca komunikaty, przyszłe raporty i wybrane ruchy kursów. Odczyt własnej listy wymaga zalogowania.
- **[`analiza-wynikow-gpw`](plugins/agent-rynku/skills/analiza-wynikow-gpw/SKILL.md)**.
  „Przeanalizuj najnowsze wyniki XTB. Co się poprawiło, a co pogorszyło?” Porównuje wyniki oraz, gdy dane na to pozwalają, wcześniejsze oczekiwania i zachowanie kursu wokół publikacji.
- **[`analiza-spolki-gpw`](plugins/agent-rynku/skills/analiza-spolki-gpw/SKILL.md)**.
  „Prześwietl Dino Polska i powiedz, co sprawdzić w kolejnym raporcie”. Profil biznesu, wyniki, dostępne dane o wycenie i ryzyka. Dane publiczne są dostępne bez konta.
- **[`skaner-dywidendowy-gpw`](plugins/agent-rynku/skills/skaner-dywidendowy-gpw/SKILL.md)**.
  „Znajdź trzy spółki GPW do analizy dywidendowej”. Wybór kandydatów i weryfikacja historii dywidend, uchwał, terminów oraz pokrycia zyskiem, jeśli są dostępne dane. Przesiew wymaga zalogowania; wskazane spółki można sprawdzić publicznie.

Instalacja w Claude Code:

```
/plugin marketplace add agentrynku/skills
/plugin install agent-rynku@agentrynku
```

Plugin sam podłącza serwer MCP Agenta Rynku. Dane publiczne działają bez konta, a do
skanerów, portfela, alertów i tez logujesz się kontem Agenta Rynku, gdy Claude o to poprosi.
Instrukcja dla innych klientów: https://agentrynku.pl/mcp. Serwer ma pomagać
w codziennym inwestowaniu, nie służy do hurtowego pobierania danych. Dane służą
informacji, a decyzje inwestycyjne należą do użytkownika. Aktualne limity:
https://agentrynku.pl/cennik. Dane konta zużywają jednostki MCP: FREE ma 30 dziennie, do 300
miesięcznie, płatne PRO 10 000 miesięcznie, a okres próbny PRO 300 dziennie. Ile zostało, pokazuje bezpłatnie `get_mcp_usage`. Szeroki skan kosztuje 10 jednostek. Dane publiczne mają oddzielny limit dzienny.
Zużycie i doładowania prepaid: https://agentrynku.pl/usage.

Opcjonalne narzędzie asystenta Agenta Rynku przekazuje Twoje pytanie i wybrane dane z konta, które mogą obejmować niedawną historię rozmowy oraz informacje o portfelu, do innego modelu AI, który przygotowuje osobną odpowiedź. W zależności od konfiguracji usługi jest to GPT-6 Luna firmy OpenAI lub Claude Sonnet 5 firmy Anthropic. Korzystaj z tego narzędzia, gdy chcesz otrzymać osobną odpowiedź AI. Dane rynkowe można pobrać z przeznaczonych do tego narzędzi.

## License

MIT, see [LICENSE](LICENSE).
