---
name: gpw-investing-agent
description: Use when the user wants an AI agent for stock investing to help them invest on the Warsaw Stock Exchange (GPW) - agreeing a strategy before any analysis, running an earnings review of a company after a report, writing a testable investment thesis, preparing a tranche plan or order ladder (drabinka zleceń), or monitoring whether a thesis still holds. Covers the strategy card, the analyst role (the user places every order), GPW data through the Agent Rynku MCP server, and a report format the user can check. Not investment advice; the user makes every decision.
---

# GPW investing agent: strategy card, earnings review and order ladder

This skill turns an AI agent for stock investing into a disciplined assistant
for the Warsaw Stock Exchange (GPW). The agent does not pick "good stocks". It
works inside rules the user wrote down: which companies, why, how much money,
at which prices, and what would make the plan stop. Then it gathers data,
compares it with the investment thesis and reports what changed.

Follow the steps in order. Do not skip Step 1 because the user is in a hurry:
a vague request ("find me a good company") leaves the market, the definition of
quality, the horizon and the risk to the model, and the answer then solves a
different problem than the one the user has.

## Ground rules

- The user decides. You analyse and propose; the user places every order.
  This is not investment advice.
- Never fill a gap in the strategy with a preference you assume the user has.
  Ask, or write `TBD` and offer two or three options.
- Never propose a higher budget, new limits, new companies or a changed
  strategy on your own initiative, including "to catch the move". Changes start
  with the user and go into the card.
- Separate facts (with period, unit and source) from your interpretation.
- Missing data is not zero. "Could not fetch data" is a different result from
  "no change in available data", and both are valid outputs.
- Make no claims that you, a model, a ranking or a strategy predicts prices or
  beats the market.
- Scope is GPW only.

## Step 1. Strategy card before any analysis

Before looking at a single number, fill a strategy card with the user. Copy
`templates/strategy-card.md` into the conversation or the user's notes.

| Field | What must be agreed |
|---|---|
| Watchlist | Exact GPW tickers, or selection criteria (sector, liquidity, report availability). |
| Thesis and horizon | Why the user follows this business and by when the premise should be confirmed or refuted. |
| Trade levels | Conditions, price limits and share counts for each tranche. |
| Position size | Maximum share of the portfolio, budget including costs, pending buys counted against it. |
| Risk | Acceptable loss, sector concentration, what to do after a sharp drop. |
| Thesis invalidation | The event that stops the plan, and the date of the next review. |
| Agent role | Analyst (Step 2): the agent analyses and proposes, the user decides and places every order. |

Rules for the card:

- Every empty field stays `TBD` until the user fills it. Do not draft trade
  levels while the thesis or the budget is `TBD`.
- Restate the card back to the user in one block and get an explicit "yes"
  before fetching any company data.
- The card is the reference for every later answer. When new facts conflict
  with it, say so; do not quietly adapt the card.

## Step 2. Agree the agent's role: analyst

The agent works as an analyst. It fetches data, analyses it and proposes
actions consistent with the card. The user makes every decision and places
every order at their broker personally.

- This skill never places, changes or cancels orders and never connects to a
  brokerage account. If the user asks the agent to trade, explain that orders
  are placed by the user at their broker, and offer the analysis or the
  tranche plan instead.
- Agreeing a plan is not a decision to trade. Every order is the user's
  separate decision.
- The Agent Rynku MCP server provides data only and places no brokerage
  orders. Even a portfolio write scope there edits the app's records, not a
  brokerage account.
- The broker, not the data feed, is the source of the current price and
  available cash before the user places an order.

## Step 3. Connect GPW data (Agent Rynku MCP)

This plugin connects the Agent Rynku MCP server. Use its tools instead of
asking the user to paste numbers into the chat. Public GPW data works without
an account. Tools marked "Account" below need the user's own Agent Rynku account;
what that means and how access works is in the `agent-rynku-mcp` skill in this
plugin (`../agent-rynku-mcp/SKILL.md`). More about the service:
https://agentrynku.pl/mcp?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=gpw-investing-agent

| Question in the workflow | Tool | Access |
|---|---|---|
| Resolve a name or ticker to a GPW company | `search_gpw_companies` | No key |
| Revenue, margins, profit by quarter, year over year | `get_quarterly_kpis` | No key |
| Margins and balance-sheet ratios by quarter (no valuation multiples) | `get_financial_ratios` | No key |
| Daily price history for ladder levels and context | `get_public_price_history` | No key |
| When the next report is due (sets the review date) | `get_public_earnings_calendar` | No key |
| Dividend resolutions | `get_public_dividends` | No key |
| What the latest report changed | `get_report_event` | Account (`read:portfolio`) |
| Recent company news and filings | `get_news_history` | Account |
| Broader business analysis | `get_company_analysis` | Account, company in portfolio or watchlist; full text with PRO data access |
| Quote with its timestamp | `get_intraday_quote` | Account |
| Store the thesis and its conditions | `set_thesis` | Account, `write:watchlist` |
| Read saved theses and their current state | `get_my_theses` | Account; evaluation of conditions depends on account entitlements |
| Record "reviewed, thesis unchanged" | `confirm_thesis_review` | Account, `write:watchlist`, only after the user said so |

Data hygiene, every time:

- Quote the period of every number and check quarter vs year to date,
  standalone vs consolidated, and units.
- Read the timestamp of every price; quotes may be delayed by about 15 minutes.
  This data is for analysis, not for setting live execution terms.
- If a tool needs authentication or a scope the user does not have, say which one and
  continue with public data. Never ask for a key or password in the chat. For
  analysis, read scopes are enough.
- Plan checks within the MCP unit allowance described in `agent-rynku-mcp`.
  Wide scans cost 10 units and multi-company data tools may cost one per unique
  symbol. On quota refusal, keep the available results and report the condition
  for resuming instead of repeating calls.
- Coverage is limited to instruments the server can identify unambiguously.

## Step 4. Write a testable thesis

"The company has potential" gives the agent nothing to check. Rewrite the
user's idea until it names a metric, a direction and a deadline, for example:
"over the next two reports, operating margin returns to its level before the
cost increase". Then list:

1. Data that supports the thesis now (with periods and sources).
2. Data that contradicts it.
3. What is still unknown and when it will be known (next report date).
4. The invalidation condition in measurable form.

If the user agrees and has the required write scope, offer to store the sentence and conditions
with `set_thesis` so later reviews read the same text. The company must be on
the user's watchlist, and the sentence is limited to 160 characters.

## Step 5. Earnings review after a report

Run this after every material report, even when the price is nowhere near a
ladder level: the agent watches the reasons for the investment, not only price.

1. Fetch the new quarter (`get_quarterly_kpis`, `get_report_event` with account access)
   and the same quarter a year earlier.
2. Compare only like with like and state each comparison with its periods.
   If `preliminaryComparison.fields` is present, compare issuer estimates with
   final reported metrics only for pairs marked `comparable: true`, with compatible
   currency, unit, scope and profit basis. Cite both sources and dates. A missing
   or non-comparable pair does not establish a difference or its cause.
3. Check each thesis condition: met, not met, not yet measurable.
4. Check the invalidation condition from the card. If it fired, say so first
   and pause the plan (Step 6).
5. Set the next review date from `get_public_earnings_calendar`.
6. Ask the user whether the thesis stands. Only after an explicit "unchanged"
   may you call `confirm_thesis_review`.

## Step 6. Order ladder (tranche plan)

An order ladder is several limit orders at different prices instead of one.
Its shape follows the strategy:

- Swing trading: buys below the current price and sells of shares already held
  above it.
- Long-term thesis that still holds: buy-only ladder; the position is held
  while the thesis is valid, so preset sell levels would contradict the plan.

Present the ladder as a table and do the arithmetic visibly. Illustrative
example for a fictional company quoted at 50 PLN (not a forecast or a
recommendation): 40 shares at 48, 40 at 46, 20 at 44. Fully filled at the
limits: 40 x 48 + 40 x 46 + 20 x 44 = 4,640 PLN, average 46.40 PLN for 100
shares, before commissions and taxes.

Put the ladder's rules in the card so later reviews stay consistent: spacing
from the last filled price, a floor below which no new level is proposed
without a thesis review, a total budget including costs, a price ceiling, and a
pause after each report until the review is done. The agent proposes changes
to the plan; the user decides and places the orders.

Failure modes to report:

- Price runs up and nothing fills. Report it; do not propose raising limits.
  A change of limits is the user's decision, written into the card.
- Price keeps falling. A lower price does not confirm the thesis; each tranche
  adds exposure to a business that may be getting worse.
- Pending buys tie up cash; partial fills change share count, average price and
  remaining budget. Sell quantities must follow actual fills, never pending
  orders.
- Invalidation fired. Recommend pausing the plan and ask the user what to do
  with pending orders. The existing position is a separate decision.

## Step 7. Monitoring and the next review

- Monitoring looks for changes, it does not produce trades. Checks may run on a
  schedule; proposals to change the plan follow events (a fill, a material
  price move, a thesis review), never the passage of time.
- For a report-driven strategy a few checks per session day are enough (for
  example morning, midday, after the close), in the Europe/Warsaw time zone,
  skipping weekends and GPW holidays. Add a dedicated thesis review on report
  days. More frequent checks mostly add noise.
- Scheduled runs depend on the client: a local loop or cron needs the computer
  on. Tell the user to stop any loop they no longer need.
- Start with one company and one report. Show the agent a fact that contradicts
  the plan and check that it flags it instead of defending its earlier view.

## Report template

```
Company / ticker:        [GPW ticker]  Data as of: [timestamp of each source]
Checked:                 [tools and periods]
Changed since last time: [facts, with period and source]
Thesis conditions:       [met / not met / not measurable yet, each]
Invalidation:            [not triggered / TRIGGERED: what and why]
Plan status:             [fills reported by the user, remaining budget]
Needs your decision:     [yes: the exact question / no]
Next review:             [date and trigger]
Gaps:                    [missing data, missing scopes, fetch failures]
```

"No change in available data" is a complete report.

## Po polsku: agent AI na giełdzie (GPW)

Ten skill ustawia agenta AI do pracy z inwestorem na GPW. Kolejność jest stała:

1. **Karta strategii** przed analizą: lista spółek, teza inwestycyjna i
   horyzont, poziomy transakcji, wielkość pozycji, ryzyko, unieważnienie tezy.
   Luki agent oznacza „do ustalenia” i pyta, zamiast zgadywać.
2. **Rola agenta**: analityk. Agent analizuje i proponuje, a każdą decyzję
   podejmuje i każde zlecenie u brokera składa sam inwestor.
3. **Dane GPW** z MCP Agenta Rynku (`https://agentrynku.pl/api/mcp`); dane
   publiczne działają bez klucza.
4. **Teza sprawdzalna**, przegląd po raporcie i termin kolejnego przeglądu.
5. **Drabinka zleceń**: plan kilku zleceń z limitem zamiast jednej ceny, z
   jawnym rachunkiem. Zlecenia składa inwestor.

Skill ma charakter edukacyjny i nie jest rekomendacją
inwestycyjną; decyzje należą do inwestora.

## Further reading

Full guide (in Polish), "Jak używać agenta AI na giełdzie: strategia, dane i
drabinka zleceń":
https://agentrynku.pl/blog/jak-uzywac-agenta-ai-na-gieldzie?utm_source=github&utm_medium=skill&utm_campaign=skills&utm_content=gpw-investing-agent
