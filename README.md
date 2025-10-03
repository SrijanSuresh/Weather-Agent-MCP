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

# Weather-Agent-MCP