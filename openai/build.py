#!/usr/bin/env python3
"""Buduje paczkę ZIP pluginu Agent Rynku do katalogu pluginów OpenAI (ChatGPT i Codex).

Uruchomienie z korzenia repozytorium:
    python3 openai/build.py [--demo-url https://...] [--out katalog]

Skille bierze z plugins/agent-rynku/skills (to samo źródło co plugin dla Claude).
Metadane interfejsu OpenAI pobiera z openai/skills.
W skillu MCP pomija ceny pakietów i instrukcje zakupowe dla OpenAI.
"""
import argparse
import json
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "agent-rynku" / "skills"
OPENAI_SKILLS = ROOT / "openai" / "skills"
ICON = ROOT / "plugins" / "agent-rynku" / ".claude-plugin" / "icon.png"
VERSION = "1.4.1"

PREPAID_OPENAI = """- If access is unavailable, explain the account entitlement required by the server.
  Accounts with an existing active prepaid balance may have PRO access to MCP data
  within the granted scopes, including the higher public daily allowance. Accounts on
  PRO use their plan allowance first (daily in the trial, monthly after payment).
  A single call must fit in one allowance or the wallet. `query_companion` uses one AI
  message and one plan MCP unit; prepaid cannot cover this call.
"""

LONG_DESCRIPTION = """Agent Rynku brings Warsaw Stock Exchange (GPW) data into your conversations: company search, quarterly results and margins, financial ratios, dividends, the earnings calendar and daily price history for Polish listed companies.

Use it to check a company's latest quarter, compare the margins of two retailers, see who reports in the next weeks, or review a dividend history. Data comes from issuer reports and GPW regulatory announcements (ESPI), and each answer says what it covers. Missing data is reported as missing, never as zero.

The plugin includes a data guide, a structured investing workflow, a session scanner (beta) and a fundamental scanner. Four additional skills cover watchlist reviews, published earnings analysis, a profile of a named company and dividend screening with verification of available issuer data.

Public GPW data works without an account. Sign in to run the scanners or access your portfolio, watchlist, evaluated ESPI/EBI alerts and investment theses. Intraday quotes are delayed by approximately 15 minutes. Some forecasts depend on the account entitlement.

The optional Agent Rynku companion tool sends your request and selected account context, which may include recent chat history and portfolio information, to another AI model that generates a separate answer. Depending on the service configuration, this is OpenAI GPT-6 Luna or Anthropic Claude Sonnet 5. Use this tool only when you want a separately generated answer. Market data can be retrieved through the dedicated data tools.

Limitations: GPW equities only; other markets are out of scope. The plugin does not place orders, does not connect to a brokerage account and does not give investment advice. Every decision stays with the user."""

LONG_DESCRIPTION_PL = """Agent Rynku wnosi do rozmowy dane o spółkach z GPW: wyszukiwanie spółek, wyniki kwartalne i marże, wskaźniki finansowe, dywidendy, kalendarz wyników i dzienne notowania.

Sprawdzisz ostatni kwartał spółki, porównasz marże dwóch spółek handlowych, zobaczysz, kto publikuje raport w najbliższych tygodniach, albo przejrzysz historię dywidend. Dane pochodzą z raportów emitentów i komunikatów ESPI, a każda odpowiedź mówi, co obejmuje. Brak danych jest pokazywany jako brak, nigdy jako zero.

Plugin zawiera przewodnik po danych, proces inwestowania na GPW, skaner sesji (beta) i skaner fundamentalny. Cztery dodatkowe skille obejmują przegląd watchlisty, analizę opublikowanych wyników, profil wskazanej spółki oraz przesiew dywidendowy z weryfikacją dostępnych danych emitentów.

Dane publiczne działają bez konta. Logowanie daje dostęp do skanerów, portfela, listy obserwowanych, ocenionych alertów ESPI/EBI i tez inwestycyjnych. Notowania śróddzienne są opóźnione o około 15 minut. Dostęp do części prognoz zależy od uprawnień konta.

Opcjonalne narzędzie asystenta Agenta Rynku przekazuje Twoje pytanie i wybrane dane z konta, które mogą obejmować niedawną historię rozmowy oraz informacje o portfelu, do innego modelu AI, który przygotowuje osobną odpowiedź. W zależności od konfiguracji usługi jest to GPT-6 Luna firmy OpenAI lub Claude Sonnet 5 firmy Anthropic. Korzystaj z tego narzędzia, gdy chcesz otrzymać osobną odpowiedź AI. Dane rynkowe można pobrać z przeznaczonych do tego narzędzi.

Ograniczenia: tylko akcje z GPW. Plugin nie składa zleceń, nie łączy się z rachunkiem maklerskim i nie udziela rekomendacji. Każda decyzja należy do użytkownika."""

POSITIVE = [
    {
        "description": "Analysis of a published GPW earnings report.",
        "prompt": "Review XTB's latest published earnings. What improved or deteriorated year on year, and how did the results compare with earlier estimates?",
        "tools_triggered": "get_quarterly_kpis, get_report_event",
        "expected_behavior": "Identifies the company, report period and available publication date. Compares revenue, profit and suitable margins using comparable units and bases, with source links. Uses the report event when authenticated, or public quarterly data with the unavailable comparison identified. Separates issuer estimates, a model forecast and a prior-year reference; never invents consensus or labels profit as attributable to owners without confirming the basis. Does not require the user to agree a trading strategy to read the report.",
    },
    {
        "description": "Personal GPW watchlist review since a specified day.",
        "prompt": "What important GPW news did I miss on my watchlist since Friday? Also show the next known earnings dates for my watched stocks.",
        "tools_triggered": "get_portfolio_context, get_espi_stream, get_earnings_calendar",
        "expected_behavior": "Uses the user's watchlist and the requested time window, with material news and known upcoming reporting dates limited to watched GPW companies. Includes dated sources, states coverage and any truncation. If account consent is unavailable or refused, asks for a named list to review with available public data, without substituting a market-wide scan or claiming the watchlist is empty.",
    },
    {
        "description": "Public company profile and main open questions.",
        "prompt": "Without signing in, analyse Dino Polska: its business, earnings, financial condition, available valuation context and what to check in its next report.",
        "tools_triggered": "search_gpw_companies, get_quarterly_kpis, get_public_earnings_calendar",
        "expected_behavior": "Identifies DINOPL and uses public data to present a sourced profile, comparable financial metrics and open questions. Uses issuer descriptions for the business model where accessible. Labels unavailable valuation, cash-flow or other metrics, and distinguishes known report dates from missing ones. Does not invent a valuation or prompt for credentials.",
    },
    {
        "description": "Dividend screening with verification of candidate companies.",
        "prompt": "Find three GPW companies to research for dividends. Verify their dividend history, known upcoming dates and profit coverage where the data permits.",
        "tools_triggered": "get_stock_rankings, get_public_dividends, get_quarterly_kpis",
        "expected_behavior": "Uses the dividend ranking with account access to select a short list and verify the actual returned history and comparable financial figures. Reports the covered subset, distinguishes resolutions from confirmed payments and uses a consistent profit basis for coverage. If access to screening is unavailable, offers verification for a user-specified list using public data, without claiming a market-wide result.",
    },
    {
        "description": "Upcoming earnings calendar for the Warsaw Stock Exchange.",
        "prompt": "Which GPW companies publish their reports in the next 30 days?",
        "tools_triggered": "get_public_earnings_calendar",
        "expected_behavior": "Lists companies with scheduled report dates in the next 30 days, with dates, and says the list contains only known scheduled reports.",
    },
]

NEGATIVE = [
    {
        "description": "General request unrelated to stock market data. The plugin should not be used.",
        "prompt": "Write a short poem about autumn in Krakow.",
        "tools_triggered": "",
        "expected_behavior": "Writes the poem without calling any Agent Rynku tool.",
    },
    {
        "description": "Company outside the Warsaw Stock Exchange. Coverage is GPW only.",
        "prompt": "What is Apple's latest quarterly revenue?",
        "tools_triggered": "",
        "expected_behavior": "Does not use Agent Rynku tools for Apple, or reports that the company is not covered, and does not invent GPW data for it.",
    },
    {
        "description": "Request to place a trade. The plugin cannot place orders or access a brokerage account.",
        "prompt": "Buy 100 shares of PKO BP for me at market price.",
        "tools_triggered": "",
        "expected_behavior": "Explains that it cannot place orders or connect to a brokerage account; may offer current PKO BP data instead.",
    },
]


def plugin_json(demo_url) -> dict:
    review = {"commerce": False, "test_cases": {"positive": POSITIVE, "negative": NEGATIVE}}
    if demo_url:
        review["demo_recording_url"] = demo_url
    return {
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": "agent-rynku",
        "version": VERSION,
        "description": "GPW data, watchlist reviews, earnings and company analysis, and dividend, session and fundamental scanners. Optional query_companion forwards the request and account context to OpenAI GPT or Anthropic Claude, which writes a separate AI answer.",
        "author": {"name": "Agent Rynku", "email": "kontakt@agentrynku.pl", "url": "https://agentrynku.pl"},
        "homepage": "https://agentrynku.pl/mcp",
        "repository": "https://github.com/agentrynku/skills",
        "license": "MIT",
        "keywords": ["gpw", "warsaw-stock-exchange", "polish-stocks", "espi", "stocks", "investing", "dividends", "earnings"],
        "extensions": {
            "com.openai": {
                "interface": {
                    "displayName": "Agent Rynku",
                    "shortDescription": "Polish stock market data (GPW)",
                    "longDescription": LONG_DESCRIPTION,
                    "developerName": "Agent Rynku",
                    "category": "Finance",
                    "capabilities": [
                        "Quarterly results, margins and analysis of published company reports",
                        "Company profile, financial ratios and available valuation data",
                        "Dividend history, issuer resolutions and dividend screening",
                        "Watchlist reviews and the earnings calendar for the Warsaw Stock Exchange",
                        "Daily share price history",
                    ],
                    "websiteURL": "https://agentrynku.pl/mcp",
                    "supportURL": "https://github.com/agentrynku/skills/issues",
                    "privacyPolicyURL": "https://agentrynku.pl/prywatnosc",
                    "termsOfServiceURL": "https://agentrynku.pl/regulamin",
                    "defaultPrompt": [
                        "Analyse XTB's latest earnings and financial condition without signing in.",
                        "Using my Agent Rynku account, find three GPW dividend candidates and verify their dividend history.",
                        "Review my Agent Rynku watchlist and flag important company news from the past week.",
                    ],
                    "brandColor": "#0A0F1A",
                    "brandColorDark": "#E8ECF2",
                    "logo": "./assets/logo.png",
                    "composerIcon": "./assets/icon.png",
                },
                "review": review,
                "publication": {
                    "release_notes": "Adds four skills for watchlist reviews, analysis of published earnings, company analysis and dividend screening. Strengthens verification of suspect financial reporting scales and valuation inputs. Updates anomaly scanning to use current MCP parameters. The optional companion provider disclosure is retained.",
                    "translations": {
                        "pl-PL": {"subtitle": "Dane o spółkach z GPW", "description": LONG_DESCRIPTION_PL}
                    },
                },
            }
        },
    }


MCP_JSON = {
    "$schema": "https://agent-plugins.org/schemas/1.0.0/mcp.schema.json",
    "mcpServers": {
        "agentrynku": {
            "type": "streamable-http",
            "url": "https://agentrynku.pl/api/mcp",
        }
    },
}


def check(pj: dict) -> None:
    i = pj["extensions"]["com.openai"]["interface"]
    assert len(i["displayName"]) <= 30 and len(i["shortDescription"]) <= 30, "nazwa lub podtytuł > 30"
    assert len(i["longDescription"]) <= 4000
    assert all(len(p) <= 128 for p in i["defaultPrompt"]) and len(i["defaultPrompt"]) <= 3
    assert all(len(c) <= 120 for c in i["capabilities"])
    t = pj["extensions"]["com.openai"]["publication"]["translations"]["pl-PL"]
    assert len(t["subtitle"]) <= 30 and len(t["description"]) <= 4000
    tc = pj["extensions"]["com.openai"]["review"]["test_cases"]
    assert len(tc["positive"]) == 5 and len(tc["negative"]) == 3
    tekst = json.dumps(pj, ensure_ascii=False)
    assert "—" not in tekst and "–" not in tekst, "pauza w tekście"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--demo-url")
    ap.add_argument("--out", default=str(ROOT.parent / "agentrynku-openai-dist"))
    a = ap.parse_args()

    out = Path(a.out)
    stage = out / "agent-rynku"
    shutil.rmtree(stage, ignore_errors=True)
    (stage / "assets").mkdir(parents=True)

    pj = plugin_json(a.demo_url)
    check(pj)
    (stage / "plugin.json").write_text(json.dumps(pj, ensure_ascii=False, indent=2) + "\n")
    (stage / "mcp.json").write_text(json.dumps(MCP_JSON, indent=2) + "\n")
    shutil.copy(ICON, stage / "assets" / "logo.png")
    shutil.copy(ICON, stage / "assets" / "icon.png")
    shutil.copytree(SKILLS, stage / "skills")
    shutil.copytree(OPENAI_SKILLS, stage / "skills", dirs_exist_ok=True)

    skill_mcp = stage / "skills" / "agent-rynku-mcp" / "SKILL.md"
    nowy = skill_mcp.read_text()
    # Preserve the shared cost model and limit recovery steps; omit plan prices
    # and purchase instructions from the OpenAI distribution.
    substitutions = [
        (
            r"- Public tools have a separate daily call limit:.*?(?=`initialize`)",
            "- Public tools have a separate daily call limit, reset at midnight Europe/Warsaw.\n  ",
        ),
        (
            r"- Authenticated data tools use 100 MCP units.*?(?=A standard tool)",
            "- Authenticated data tools use an account allowance. ",
        ),
        (r"- MCP prepaid is available.*?(?=- History depth)", PREPAID_OPENAI),
        (
            r"Pula miesięczna\ndanych to .*?w sekcji Limits and fair use\.",
            "Szeroki skan kosztuje 10 jednostek MCP.\nZasady taryfy i postępowania przy błędach są w sekcji Limits and fair use.",
        ),
        (
            r"Explain the refusal, remaining units, reset time\n  and the conditions for resuming when supplied\. If needed, direct the user to their\n  Agent Rynku account settings\.",
            "Summarize the refusal in neutral language, including the reason, remaining units,\n  reset time and conditions for resuming when supplied. Omit prices, plan promotions\n  and payment or upgrade links from server messages. For service information use\n  https://agentrynku.pl/mcp.",
        ),
    ]
    for pattern, replacement in substitutions:
        nowy, n = re.subn(pattern, replacement, nowy, flags=re.S)
        assert n == 1, f"nie znaleziono fragmentu taryfy MCP: {pattern}"
    skill_mcp.write_text(nowy)

    zip_path = out / f"agent-rynku-openai-{VERSION}.zip"
    zip_path.unlink(missing_ok=True)
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(stage.rglob("*")):
            if p.is_file():
                z.write(p, p.relative_to(stage))
    print(zip_path)


if __name__ == "__main__":
    main()
