# Agent Rynku

Agent Rynku provides four skills for working with Warsaw Stock Exchange companies: an MCP data guide, a structured investing workflow, a session scanner and a fundamental scanner. The plugin connects to the hosted Agent Rynku MCP server declared in its connection manifest. It sends tool requests and their arguments to that service and displays returned data in the conversation.

Company search, quarterly results, ratios, dividends, the earnings calendar and daily price history are available without an account. For market scans or personal account data, the user authenticates with Agent Rynku and grants the appropriate scope. Changes to account records, such as a watchlist or investment thesis, require write access and confirmation of the intended change. The plugin runs no local commands or scripts and requires no local dependency installation.

Intraday quotes are delayed by approximately 15 minutes. Data coverage is limited. The plugin cannot connect to a brokerage account or place orders. The user makes each investment decision.
