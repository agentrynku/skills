---
name: agent-rynku-mcp
description: Use the Agent Rynku MCP server (agentrynku.pl) for Warsaw Stock Exchange (GPW, Giełda Papierów Wartościowych) data. Use when the user asks about Polish listed companies, GPW quotes or price history, ESPI/EBI announcements, quarterly results and margins, dividends, the earnings calendar, or their own Agent Rynku portfolio, watchlist and alerts.
---

# Agent Rynku MCP: GPW data for your agent

## Po polsku w skrócie

Agent Rynku (https://agentrynku.pl) udostępnia dane o spółkach z GPW przez serwer MCP
pod adresem `https://agentrynku.pl/api/mcp` (Streamable HTTP). Sześć narzędzi z danymi
publicznymi działa bez konta i bez klucza. Portfel, obserwowane, alerty, komunikaty ESPI,
analizy i notowania bieżące wymagają konta użytkownika: do odczytu wystarczy logowanie
kontem Agenta Rynku, a zapis (np. obserwowane, tezy) wymaga klucza API z zakresem
zapisu, który użytkownik zakłada sam (instrukcja: https://agentrynku.pl/mcp). Serwer ma pomagać w codziennym
inwestowaniu, nie służy do hurtowego pobierania danych. Dane służą informacji, decyzje
inwestycyjne należą do użytkownika. Brak danych nie oznacza zera.

## What the server is

- Endpoint: `https://agentrynku.pl/api/mcp`, transport Streamable HTTP.
- Coverage: equities listed on the Warsaw Stock Exchange (GPW) only. Only unambiguously
  identified GPW instruments are returned. Other markets are out of scope.
- Sources: issuer reports and GPW regulatory announcements (ESPI), plus evaluated Polish
  financial news for keyed users.
- Not investment advice. The server returns data and calculations; it does not place
  orders, does not connect to a brokerage account and does not tell the user what to buy
  or sell. Say so when the user asks for a recommendation, and leave the decision to them.

## Connecting

This plugin declares the server (`https://agentrynku.pl/api/mcp`), so the
tools are available once the plugin is installed. Public data needs no account.
For personal tools (portfolio, watchlist, alerts, theses) the user signs in with
their Agent Rynku account when the client asks (OAuth). Never ask the user to
paste a password or key into the chat. Setup for other clients:
https://agentrynku.pl/mcp (English: https://agentrynku.pl/en/mcp).

### The API key

Signing in with the account (OAuth) gives read access (`read:*` scopes). Write
tools (`write:*` scopes, e.g. `modify_watchlist`, `set_thesis`) need an API key with
that scope, set up by the user as described at https://agentrynku.pl/mcp.
The server never issues credentials by itself. Only the human user can create a key:
they sign in at https://agentrynku.pl, open the key settings linked from
https://agentrynku.pl/mcp, choose the key's scopes and copy it. Keys start with `sk-syg-`.
Read scopes (`read:*`) open portfolio, alerts, forecasts, analyses and market drivers;
write scopes (`write:portfolio`, `write:watchlist`, `write:profile`, `write:alerts`) are
separate, so a key without them changes nothing on the account. Never ask the user to
paste a key into chat logs or commit it to a file. Without sign-in or a key,
`tools/list` shows only the public tools; with them it shows the tools the granted
scopes allow. Called with a key, the six public tools need the
`read:forecast` scope; a key without it does not see them.

## Public tools (no key)

| Tool | What it returns |
| --- | --- |
| `search_gpw_companies` | Active GPW companies by name, ticker, alias or ISIN; canonical symbol, ISIN, public URL. Up to 20 results. |
| `get_quarterly_kpis` | Quarterly KPIs from issuer reports (revenue, EBITDA, net income, EPS, balance sheet, cash flow), up to 20 quarters, with currency, units, scope and sources. |
| `get_financial_ratios` | Quarterly EBITDA, operating and net margins plus equity/assets, each with its formula. No price-based multiples. |
| `get_public_earnings_calendar` | Known scheduled GPW reports over the next 1 to 90 days. |
| `get_public_dividends` | Known issuer dividend resolutions (WZA and qualified board decisions, including interim dividends): amount per share, currency, dates, source. |
| `get_public_price_history` | Stored daily OHLCV, 1 to 3650 calendar days, up to 500 candles (default 250), with price scale and adjustment metadata. No intraday. |

Start with `search_gpw_companies`, then pass the canonical symbol to the other tools.

## Tools that need the user's key

A selection of the most useful ones, with the scope each needs. The full catalogue with
access levels is at https://agentrynku.pl/docs/katalog.

| Tool | Scope | Use it for |
| --- | --- | --- |
| `get_portfolio_context` | `read:portfolio` | Holdings, watchlist and per-company snapshots of the user. |
| `get_daily_brief` | `read:portfolio` | Today's short note on the user's portfolio and watchlist. |
| `get_earnings_calendar` | `read:portfolio` | Upcoming reports for the user's companies, with the last reported quarter. |
| `get_report_event` | `read:portfolio` | One periodic report as an event: figures, what it changed. |
| `get_alerts` | `read:alerts` | Evaluated news alerts delivered to the user. |
| `get_espi_stream` | `read:alerts` | Latest ESPI announcements of the whole market or of watched companies. |
| `get_news_history` | `read:alerts` | All evaluated news for one symbol, also below the alert threshold. |
| `get_company_analysis` | `read:analysis` | AI fundamental analysis of an owned or watched company; check `isStale`. |
| `get_company_dossier` | `read:analysis` | Durable strengths, weaknesses and open risks of a company. |
| `get_earnings_deepdive` | `read:analysis` | Deep dive into a quarterly report. |
| `get_wza_summary` | `read:analysis` | Summary of the latest shareholder meeting (WZA) resolutions. |
| `get_intraday_quote` | `read:forecast` | Delayed intraday quote for 1 to 10 symbols. |
| `get_price_series` | `read:forecast` | OHLC candles and realized volatility, daily or intraday. |
| `get_dividends` | `read:forecast` | Dividend history and known upcoming dividends of one company. |
| `get_forecast` | `read:forecast` | Earnings forecast (revenue, EBITDA, net income, EPS); no price target. |
| `compare_symbols` | `read:forecast` | Head-to-head metrics table for 2 to 10 symbols. |
| `whats_moving_now` | `read:forecast` | One-call picture of what is moving on GPW right now. |
| `sector_pulse_pl` | `read:forecast` | GPW sector moves for the current or last session. |
| `get_drivers` | `read:drivers` | Macro drivers: commodities, FX, rates. |
| `modify_watchlist` | `write:watchlist` | Add or remove watched symbols, set alert thresholds. Confirm with the user first. |
| `query_companion` | `chat:companion` | Ask the Agent Rynku companion in Polish; uses the account's AI message allowance. |

If a call fails with `Forbidden: missing scope`, tell the user which scope the key lacks
and that they can create a key with it as described at https://agentrynku.pl/mcp.

## Limits and fair use

The MCP server exists to help your agent with everyday investing, not for bulk
downloading of data. Ask for what the user's question needs: one company, a handful of
quarters, the user's own list. Do not loop over the whole market.

- Public data tools have a daily call limit: 200 per source address without a key, 1000
  per account with a FREE key, 1500 with a PRO key, reset at midnight Europe/Warsaw.
  `initialize` and `tools/list` are not counted.
- Other keyed tools use the account's monthly MCP allowance (at the time of writing 100
  calls per month on FREE and 10 000 on PRO). `get_quarterly_kpis` called with a key
  returns fuller data and counts against that allowance.
- Multi-company tools count per company: `compare_symbols` and `get_intraday_quote` up to
  10 symbols, `get_earnings_deepdive` and `get_drivers` up to 20.
- History depth for external clients: ESPI announcements 30 days back, news 90 days,
  historical rankings 30 days. Older ranges are trimmed and the response says so.
- Current limits: https://agentrynku.pl/cennik. The user sees their own usage at
  https://agentrynku.pl/usage.

### When a limit is hit

- HTTP 429: too many requests in a short time. Wait for the `Retry-After` header, then
  retry once.
- JSON-RPC error `-32000`: a daily or monthly limit is used up. Show the user the error
  message as it is (it says what ran out, when it resets and what to do next). Do not
  retry in a loop and do not switch to scraping another site to get around it.

## Reading the answers

- Missing data is not zero. `null`, an empty list or `totalEntries: 0` mean "we have no
  record", never "the value is 0" or "the company pays no dividend". Say that the data is
  missing.
- Calendar and dividend coverage is incomplete: an empty calendar does not prove that no
  report is coming. An approved dividend is not proof that it was paid.
- `netIncomePLN` is profit attributable to owners of the parent; group total is a
  separate field. Keep units and currency as returned; do not convert silently.
- Responses carry sources, dates (for example `asOf`) and flags such as `truncated`,
  `isStale` or `reason`. Pass the date and source on to the user, and say when data is
  stale or truncated.
- Intraday quotes are delayed, not a licensed real-time feed.
- Only unambiguously identified GPW instruments are returned. Search first rather than
  guessing a symbol.
- Do not present the Agent Rynku score or any ranking as a prediction of returns, and do
  not turn the data into buy or sell advice.

## Example flows

**1. "What happened today with company X?"**
`search_gpw_companies` for the symbol. With a key: `get_news_history` for that symbol, or
`get_espi_stream` with `period: dzis` and the company name in `q`, then
`get_intraday_quote`. Without a key: say that
announcements and quotes need an account, and offer `get_public_price_history` for the
last sessions. Summarize with times and links to sources.

**2. Portfolio review after quarterly results**
`get_portfolio_context` for holdings, `get_earnings_calendar` with past reports included
for who already reported, then `get_report_event` or `get_quarterly_kpis` per company
that did. Show revenue and profit changes y/y and q/q with the report as the source, and
list companies still waiting to report.

**3. Earnings calendar for the week**
`get_public_earnings_calendar` with `daysAhead: 7` (public). With a key,
`get_earnings_calendar` narrows it to the user's portfolio and watchlist. Remind the user
that dates can move and coverage is incomplete.

**4. Compare two companies' ratios**
`search_gpw_companies` for both, then `get_financial_ratios` and `get_quarterly_kpis` for
the same number of quarters each. With a key, `compare_symbols` gives one table. Compare
like with like (same quarters, same basis) and state where data is missing.

**5. Dividend check**
`get_public_dividends` for the company: amount per share, dates and source. If nothing
comes back, say there is no known resolution in the data, not that there is no dividend.

**6. "Why is the market moving?"**
With a key: `whats_moving_now`, then `sector_pulse_pl` for sector detail and
`get_drivers` for commodities and FX. Report the data and its timestamp; leave the
conclusion to the user.

## More

- Documentation per public tool with real requests and responses: https://agentrynku.pl/docs
- Machine-readable descriptor: https://agentrynku.pl/.well-known/ai-catalog.json
- Agent-facing overview: https://agentrynku.pl/llms.txt
