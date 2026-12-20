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
VERSION = "1.3.7"

PREPAID_OPENAI = """- If access is unavailable, explain the account entitlement required by the server.
  Accounts with an existing active prepaid balance may have PRO access to MCP data
  within the granted scopes, including the higher public daily allowance. Accounts on
  PRO use their plan allowance first (daily in the trial, monthly after payment).
  A single call must fit in one allowance or the wallet. `query_companion` uses one AI
  message and one plan MCP unit; prepaid cannot cover this call.
"""

LONG_DESCRIPTION = """Agent Rynku brings Warsaw Stock Exchange (GPW) data into your conversations: company search, quarterly results and margins, financial ratios, dividends, the earnings calendar and daily price history for Polish listed companies.

Use it to check a company's latest quarter, compare the margins of two retailers, see who reports in the next weeks, or review a dividend history. Data comes from issuer reports and GPW regulatory announcements (ESPI), and each answer says what it covers. Missing data is reported as missing, never as zero.

The plugin includes a guide to using Agent Rynku data, a structured investing workflow, a session scanner (beta) for selected price moves and issuer filings, and a fundamental scanner for revenue growth and margins.

Public GPW data works without an account. Sign in to run the scanners or access your portfolio, watchlist, evaluated ESPI/EBI alerts and investment theses. Intraday quotes are delayed by approximately 15 minutes. Some forecasts depend on the account entitlement.

The optional Agent Rynku companion tool sends your request and selected account context, which may include recent chat history and portfolio information, to another AI model that generates a separate answer. Depending on the service configuration, this is OpenAI GPT-6 Luna or Anthropic Claude Sonnet 5. Use this tool only when you want a separately generated answer. Market data can be retrieved through the dedicated data tools.

Limitations: GPW equities only; other markets are out of scope. The plugin does not place orders, does not connect to a brokerage account and does not give investment advice. Every decision stays with the user."""

LONG_DESCRIPTION_PL = """Agent Rynku wnosi do rozmowy dane o spółkach z GPW: wyszukiwanie spółek, wyniki kwartalne i marże, wskaźniki finansowe, dywidendy, kalendarz wyników i dzienne notowania.

Sprawdzisz ostatni kwartał spółki, porównasz marże dwóch spółek handlowych, zobaczysz, kto publikuje raport w najbliższych tygodniach, albo przejrzysz historię dywidend. Dane pochodzą z raportów emitentów i komunikatów ESPI, a każda odpowiedź mówi, co obejmuje. Brak danych jest pokazywany jako brak, nigdy jako zero.

Plugin zawiera przewodnik po danych Agenta Rynku, proces inwestowania na GPW, skaner sesji (beta) z wybranymi ruchami i komunikatami emitentów oraz skaner fundamentalny do sprawdzania wzrostu przychodów i marż.

Dane publiczne działają bez konta. Logowanie daje dostęp do skanerów, portfela, listy obserwowanych, ocenionych alertów ESPI/EBI i tez inwestycyjnych. Notowania śróddzienne są opóźnione o około 15 minut. Dostęp do części prognoz zależy od uprawnień konta.

Opcjonalne narzędzie asystenta Agenta Rynku przekazuje Twoje pytanie i wybrane dane z konta, które mogą obejmować niedawną historię rozmowy oraz informacje o portfelu, do innego modelu AI, który przygotowuje osobną odpowiedź. W zależności od konfiguracji usługi jest to GPT-6 Luna firmy OpenAI lub Claude Sonnet 5 firmy Anthropic. Korzystaj z tego narzędzia, gdy chcesz otrzymać osobną odpowiedź AI. Dane rynkowe można pobrać z przeznaczonych do tego narzędzi.

Ograniczenia: tylko akcje z GPW. Plugin nie składa zleceń, nie łączy się z rachunkiem maklerskim i nie udziela rekomendacji. Każda decyzja należy do użytkownika."""

POSITIVE = [
    {
        "description": "Latest quarterly results of a GPW company found by name.",
        "prompt": "What were ORLEN's results in the last two quarters? Revenue, net profit and margins.",
        "tools_triggered": "search_gpw_companies, get_quarterly_kpis",
        "expected_behavior": "Finds ORLEN SA (symbol PKNORLEN) and reports revenue, net profit and margins for the two most recent reported quarters, naming the quarters and noting any metric the reports do not cover.",
    },
    {
        "description": "Upcoming earnings calendar for the Warsaw Stock Exchange.",
        "prompt": "Which GPW companies publish their reports in the next 30 days?",
        "tools_triggered": "get_public_earnings_calendar",
        "expected_behavior": "Lists companies with scheduled report dates in the next 30 days, with dates, and says the list contains only known scheduled reports.",
    },
    {
        "description": "Dividend history of a company.",
        "prompt": "Show me KGHM's dividend history.",
        "tools_triggered": "get_public_dividends",
        "expected_behavior": "Lists KGHM dividends from issuer announcements (amount per share and dates where available) and states the coverage of the data.",
    },
    {
        "description": "Comparing margins of two companies.",
        "prompt": "Compare the operating and net margins of Dino Polska and Allegro in their latest quarter.",
        "tools_triggered": "get_financial_ratios",
        "expected_behavior": "Returns operating and net margins for DINOPL and ALLEGRO side by side for their latest reported quarter, and marks any margin that is missing instead of showing zero.",
    },
    {
        "description": "Share price trend over a period.",
        "prompt": "How has LPP's share price changed over the last 3 months?",
        "tools_triggered": "get_public_price_history",
        "expected_behavior": "Summarises LPP's daily closing prices over roughly the last 90 days: start and end price, percentage change, high and low.",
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
        "description": "GPW data and investing skills, including session and fundamental scanners. Optional query_companion forwards the request and account context to OpenAI GPT or Anthropic Claude, which writes a separate AI answer.",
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
                        "Quarterly results and margins of GPW companies",
                        "Margins and equity-to-assets ratio from issuer reports",
                        "Dividend history from issuer announcements",
                        "Earnings calendar for the Warsaw Stock Exchange",
                        "Daily share price history",
                    ],
                    "websiteURL": "https://agentrynku.pl/mcp",
                    "supportURL": "https://github.com/agentrynku/skills/issues",
                    "privacyPolicyURL": "https://agentrynku.pl/prywatnosc",
                    "termsOfServiceURL": "https://agentrynku.pl/regulamin",
                    "defaultPrompt": [
                        "Which GPW companies report results in the next two weeks?",
                        "Compare the margins of Dino Polska and Allegro",
                        "What were ORLEN's results in the last quarter?",
                    ],
                    "brandColor": "#0A0F1A",
                    "brandColorDark": "#E8ECF2",
                    "logo": "./assets/logo.png",
                    "composerIcon": "./assets/icon.png",
                },
                "review": review,
                "publication": {
                    "release_notes": "Discloses that the optional Agent Rynku companion sends the request and selected account context to OpenAI or Anthropic for a separately generated AI answer. The data and screening tools remain available directly.",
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
