# Agent Rynku skills: Warsaw Stock Exchange (GPW) for AI agents

Agent skills for working with Warsaw Stock Exchange (GPW) data: quotes, ESPI/EBI
announcements, quarterly results, dividends and the earnings calendar, through the
[Agent Rynku](https://agentrynku.pl/?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme)
MCP server. Works with Claude Code and any agent that reads `SKILL.md` files.

[Polski opis poniżej](#po-polsku).

## Skills

| Skill | What it does |
| --- | --- |
| [`agent-rynku-mcp`](plugins/agent-rynku/skills/agent-rynku-mcp/SKILL.md) | Teaches your agent to use the Agent Rynku MCP server: which tools work without an account, which need the user's API key, limits, how to read the answers and how to handle a limit error. Example flows: today's news about a company, portfolio review after quarterly results, earnings calendar, comparing ratios. |
| [`gpw-investing-agent`](plugins/agent-rynku/skills/gpw-investing-agent/SKILL.md) | An AI agent for stock investing on GPW, step by step: a strategy card before any analysis, analyst vs plan-executor permissions, a testable investment thesis, an earnings review after a report, an order ladder (tranche plan) and thesis monitoring. Includes a [strategy card template](plugins/agent-rynku/skills/gpw-investing-agent/templates/strategy-card.md). |

The data is for information. Investment decisions belong to the user. The skills are
educational and are not investment advice.

## Install in Claude Code

```
/plugin marketplace add agentrynku/skills
/plugin install agent-rynku@agentrynku
```

The skills do not connect the MCP server for you. Add it once:

```bash
claude mcp add --transport http agentrynku https://agentrynku.pl/api/mcp
```

Public GPW data works without a key. For portfolio, alerts, theses and other personal
tools, create a key on your account and add `--header "Authorization: Bearer YOUR_KEY"`.
Instructions for Claude, ChatGPT, Cursor and other clients:
https://agentrynku.pl/mcp?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme

## Use the skills in other agents

Each skill is a plain Markdown file. Copy its folder into your agent's skills directory if
it supports the `SKILL.md` format, or paste the content into the system prompt or project
instructions. Then connect the MCP server in your client's settings.

## Po polsku

Skille dla agentów AI, którzy pracują na danych o spółkach z GPW: notowaniach,
komunikatach ESPI/EBI, wynikach kwartalnych, dywidendach i kalendarzu wyników, przez
serwer MCP [Agenta Rynku](https://agentrynku.pl/mcp?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme).

- **`agent-rynku-mcp`** uczy agenta korzystać z MCP Agenta Rynku: które narzędzia działają
  bez konta, które wymagają klucza, jakie są limity, jak czytać odpowiedzi (brak danych to
  nie zero) i co zrobić, gdy limit się wyczerpie.
- **`gpw-investing-agent`** to agent AI na giełdzie krok po kroku: karta strategii przed
  analizą, zakres uprawnień agenta, sprawdzalna teza inwestycyjna, przegląd spółki po
  raporcie, drabinka zleceń i kontrola tezy. Na podstawie wpisu
  [Jak używać agenta AI na giełdzie](https://agentrynku.pl/blog/jak-uzywac-agenta-ai-na-gieldzie?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=readme).

Instalacja w Claude Code:

```
/plugin marketplace add agentrynku/skills
/plugin install agent-rynku@agentrynku
```

Potem dodaj serwer MCP:

```bash
claude mcp add --transport http agentrynku https://agentrynku.pl/api/mcp
```

Dane publiczne działają bez klucza. Klucz do portfela, alertów, tez i pozostałych funkcji
zakładasz na swoim koncie, instrukcja jest na https://agentrynku.pl/mcp. Serwer ma pomagać
w codziennym inwestowaniu, nie służy do hurtowego pobierania danych. Dane służą
informacji, a decyzje inwestycyjne należą do użytkownika. Aktualne limity:
https://agentrynku.pl/cennik.

## License

MIT, see [LICENSE](LICENSE).
