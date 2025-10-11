# Weather-Agent-MCP

A tiny demo project that shows a local "MCP" (microservice) exposing weather data and a small chat agent that calls that service and uses a model (GPT-5) to produce friendly replies.

This repository contains two main pieces:

- `mcp_server.py` — a small FastAPI app that proxies OpenWeather responses to `GET /weather?city=...`.
- `agent.py` — a simple interactive chat client that:
	1. accepts a user question, extracts the city,
	2. calls the local MCP server for weather data, and
	3. asks the model to craft a short answer and prints it.

 # Weather-Agent-MCP

A tiny demo project that shows a local "MCP" (microservice) exposing weather data and a small chat agent that calls that service and uses a model (GPT-5) to produce friendly replies.

This repository contains two main pieces:

- `mcp_server.py` — a small FastAPI app that proxies OpenWeather responses to `GET /weather?city=...`.
- `agent.py` — a simple interactive chat client that:
  1. accepts a user question, extracts the city,
  2. calls the local MCP server for weather data, and
  3. asks the model to craft a short answer and prints it.

## Files

- `mcp_server.py` — FastAPI service. Reads `OPENWEATHER_API_KEY` from `.env.local`.
- `agent.py` — interactive chat loop. Reads `OPENAI_API_KEY` and uses the model to format replies.
- `multiagent_demo.py` — a tiny agent-to-agent demo (TravelAgent + WeatherAgent).
- `requirements.txt` — required Python packages (fastapi, requests, openai, uvicorn).
- `.env.local` (not committed) — place your API keys here.

## Quickstart (Windows)

Prereqs: Python 3.10+, an OpenWeather API key, and an OpenAI API key. Create a virtualenv and install deps.

PowerShell (recommended):

```powershell
# create and activate venv (Windows PowerShell)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

Git Bash (or WSL):

```bash
# create and activate venv (Git Bash / WSL)
python -m venv .venv
source .venv/Scripts/activate   # Git Bash on Windows
pip install --upgrade pip
pip install -r requirements.txt
```

Create `.env.local` in the repo root (this file is ignored by the included `.gitignore`):

```
OPENWEATHER_API_KEY="your_openweather_key_here"
OPENAI_API_KEY="your_openai_key_here"
```

Start the MCP server:

```bash
uvicorn mcp_server:app --reload --port 8000
```

In another terminal, run the chat agent:

```bash
python agent.py
```

Type questions like:

- "What's the weather in Paris?"
- "Weather in New York?"

Type `exit` or `quit` to end the chat.

## Demo transcript

Example conversation after starting the server and running `python agent.py`:

```
Weather chat! Type your question (or 'exit' to quit):
You: What's the weather in Paris?
Bot: Do you mean Paris, France? (assistant clarification)
You: yes
Bot: It's currently 18°C in Paris, France with light rain. Expect showers through the evening. (model-formatted reply)
```

The agent extracts the city from your question (it handles forms like "Paris, France" or "Paris") and queries the MCP server. The model is only used to format the weather result into a friendly reply.

## Troubleshooting

- If `python agent.py` prints import errors for `openai` or `dotenv`, make sure your venv is activated and run `pip install -r requirements.txt`.
- If the agent reports `Error calling MCP server`:
  - Ensure `uvicorn mcp_server:app --reload --port 8000` is running.
  - Check that `.env.local` contains a valid `OPENWEATHER_API_KEY`.
- If OpenWeather returns an error (invalid API key or rate limit), the MCP server now returns a clear 502 with the upstream message — check the server logs or the printed response body.

## Agent-to-Agent (multi-agent) demo

This repo now includes a minimal multi-agent example, `multiagent_demo.py`, that demonstrates two cooperating agents:

- WeatherAgent — the specialist that fetches current weather from the local MCP server (`/weather`).
- TravelAgent — the planner that decides whether a trip is a good idea and requests weather from WeatherAgent when needed.

How they interact (conceptually):

1. The user asks TravelAgent a question (for example: "Should I visit Paris this weekend?").
2. TravelAgent extracts the city and asks WeatherAgent for the current weather (agent-to-agent call).
3. WeatherAgent queries the local MCP (`mcp_server.py`) and returns a JSON summary.
4. TravelAgent passes the weather JSON to the model (GPT-5) and asks for a concise travel recommendation.
5. TravelAgent returns the recommendation to the user.

Key points about this design:
- Agents are lightweight Python objects in `multiagent_demo.py` for the demo, so calls are synchronous function calls (fast and simple).
- This demonstrates delegation: a generalist agent (TravelAgent) defers to a specialist (WeatherAgent) for facts.
- In production you can separate agents into services (each with its own HTTP API) or use a messaging layer (Redis, RabbitMQ) for asynchronous coordination.

Run the multi-agent demo

1. Start the MCP server (same as before):

```bash
uvicorn mcp_server:app --reload --port 8000
```

2. Run the demo (single question):

```bash
python multiagent_demo.py "Should I visit Paris this weekend?"
```

Or run the built-in demo questions:

```bash
python multiagent_demo.py
```

You should see TravelAgent request weather from WeatherAgent (via the MCP) and then a short travel recommendation printed.

When to split agents into separate services

- Use separate services (one process per agent) when you want isolation, autoscaling, separate permissions, or independent deployment.
- Use function calls (current demo) for fast local prototyping.

Suggested next steps for multi-agent experiments

- Add an orchestrator/supervisor agent that decides which agent should handle a user question.
- Give agents memory/state (e.g., last-known city) so follow-ups can omit repeated context.
- Add a tiny HTTP wrapper so each agent becomes its own FastAPI service and agents call each other over HTTP — good for demos of distributed reasoning.
- Instrument the conversation (logs) to visualize the handoffs between agents.
