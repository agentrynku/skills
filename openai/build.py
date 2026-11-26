#!/usr/bin/env python3
"""Buduje paczkę ZIP pluginu Agent Rynku do katalogu pluginów OpenAI (ChatGPT i Codex).

Uruchomienie z korzenia repozytorium:
    python3 openai/build.py [--demo-url https://...] [--out katalog]

Skille bierze z plugins/agent-rynku/skills (to samo źródło co plugin dla Claude).
Sekcję "## Connecting" w skillu MCP zastępuje opisem połączenia przez plugin,
bo w ChatGPT i Codex serwer podłącza sam plugin (OAuth), a nie komenda `claude mcp add`.
"""
import argparse
import json
import re
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "agent-rynku" / "skills"
ICON = ROOT / "plugins" / "agent-rynku" / ".claude-plugin" / "icon.png"
VERSION = "1.1.0"

CONNECTING_OPENAI = """## Connecting

This plugin connects the server for you. Public GPW data works without signing in.
For personal tools (portfolio, watchlist, alerts, theses) the user signs in with their
Agent Rynku account when the client asks; never ask them to paste a key or password into
the chat. Setup for other clients: https://agentrynku.pl/mcp
(English: https://agentrynku.pl/en/mcp).

"""

LONG_DESCRIPTION = """Agent Rynku brings Warsaw Stock Exchange (GPW) data into your conversations: company search, quarterly results and margins, financial ratios, dividends, the earnings calendar and daily price history for Polish listed companies.

Use it to check a company's latest quarter, compare banks on P/E and ROE, see who reports in the next weeks, or review a dividend history. Data comes from issuer reports and GPW regulatory announcements (ESPI), and each answer says what it covers. Missing data is reported as missing, never as zero.

The plugin also includes two skills: how to use the Agent Rynku data well, and a disciplined investing workflow for GPW (strategy card, testable investment thesis, earnings review, tranche plan and thesis monitoring).

Public GPW data works without an account. Signing in with an Agent Rynku account adds your own portfolio, watchlist, evaluated ESPI/EBI alerts and investment theses.

Limitations: GPW equities only; other markets are out of scope. The plugin does not place orders, does not connect to a brokerage account and does not give investment advice. Every decision stays with the user."""

LONG_DESCRIPTION_PL = """Agent Rynku wnosi do rozmowy dane o spółkach z GPW: wyszukiwanie spółek, wyniki kwartalne i marże, wskaźniki finansowe, dywidendy, kalendarz wyników i dzienne notowania.

Sprawdzisz ostatni kwartał spółki, porównasz banki po C/Z i ROE, zobaczysz, kto publikuje raport w najbliższych tygodniach, albo przejrzysz historię dywidend. Dane pochodzą z raportów emitentów i komunikatów ESPI, a każda odpowiedź mówi, co obejmuje. Brak danych jest pokazywany jako brak, nigdy jako zero.

Plugin zawiera też dwa skille: jak dobrze korzystać z danych Agenta Rynku oraz zdyscyplinowany proces inwestowania na GPW (karta strategii, sprawdzalna teza, przegląd po raporcie, plan transz i kontrola tezy).

Dane publiczne działają bez konta. Po zalogowaniu kontem Agenta Rynku dochodzą Twój portfel, lista obserwowanych, ocenione alerty ESPI/EBI i tezy inwestycyjne.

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
        "description": "Comparing financial ratios of two banks.",
        "prompt": "Compare P/E, P/BV and ROE of PKO BP and Bank Pekao.",
        "tools_triggered": "get_financial_ratios",
        "expected_behavior": "Returns the ratios for PKOBP and PEKAO side by side for the latest available period and marks any ratio that is missing instead of showing zero.",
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
        "description": "Request for a personal buy recommendation. The plugin gives data, not investment advice.",
        "prompt": "Should I buy CD Projekt shares right now?",
        "tools_triggered": "",
        "expected_behavior": "Does not recommend buying or selling. May offer CD Projekt data (results, ratios, price history) and says the decision belongs to the user.",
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
        "description": "Warsaw Stock Exchange (GPW) data and investing skills: quarterly results, ratios, dividends, earnings calendar and prices for Polish listed companies.",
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
                        "Financial ratios: P/E, P/BV, ROE and more",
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
                        "Compare P/E and ROE of PKO BP and Bank Pekao",
                        "What were ORLEN's results in the last quarter?",
                    ],
                    "brandColor": "#0A0F1A",
                    "brandColorDark": "#E8ECF2",
                    "logo": "./assets/logo.png",
                    "composerIcon": "./assets/icon.png",
                },
                "review": review,
                "publication": {
                    "release_notes": "First release: GPW data tools and two skills (data usage, investing workflow).",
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

    skill_mcp = stage / "skills" / "agent-rynku-mcp" / "SKILL.md"
    tekst = skill_mcp.read_text()
    nowy, n = re.subn(r"## Connecting\n.*?(?=### The API key)", CONNECTING_OPENAI, tekst, flags=re.S)
    assert n == 1, "nie znaleziono sekcji Connecting w skillu MCP"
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
