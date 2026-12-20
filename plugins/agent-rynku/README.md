# Agent Rynku

Agent Rynku provides eight skills for working with Warsaw Stock Exchange companies: an MCP data guide, a structured investing workflow, session and fundamental scanners, a review of your watchlist, earnings analysis, a company profile and a dividend scanner. The plugin connects to the hosted Agent Rynku MCP server declared in its connection manifest. It sends tool requests and their arguments to that service and displays returned data in the conversation.

Company search, quarterly results, ratios, dividends, the earnings calendar and daily price history are available without an account. For market scans or personal account data, the user authenticates with Agent Rynku and grants the appropriate scope. Changes to account records, such as a watchlist or investment thesis, require write access and confirmation of the intended change. The plugin runs no local commands or scripts and requires no local dependency installation.

The optional Agent Rynku companion tool sends your request and selected account context, which may include recent chat history and portfolio information, to another AI model that generates a separate answer. Depending on the service configuration, this is OpenAI GPT-6 Luna or Anthropic Claude Sonnet 5. Use this tool only when you want a separately generated answer. Market data can be retrieved through the dedicated data tools.

Opcjonalne narzędzie asystenta Agenta Rynku przekazuje Twoje pytanie i wybrane dane z konta, które mogą obejmować niedawną historię rozmowy oraz informacje o portfelu, do innego modelu AI, który przygotowuje osobną odpowiedź. W zależności od konfiguracji usługi jest to GPT-6 Luna firmy OpenAI lub Claude Sonnet 5 firmy Anthropic. Korzystaj z tego narzędzia, gdy chcesz otrzymać osobną odpowiedź AI. Dane rynkowe można pobrać z przeznaczonych do tego narzędzi.

Intraday quotes are delayed by approximately 15 minutes. Data coverage is limited. The plugin cannot connect to a brokerage account or place orders. The user makes each investment decision.
