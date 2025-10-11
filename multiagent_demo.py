"""
Minimal multi-agent demo: TravelAgent and WeatherAgent.
Run: python multiagent_demo.py

What it does:
- TravelAgent receives a user question (e.g. "Should I visit Paris this weekend?")
- TravelAgent extracts the city and asks WeatherAgent.get_weather(city)
- WeatherAgent queries the local MCP server (/weather)
- TravelAgent asks the model to produce a concise recommendation using the weather data

This keeps the agent-to-agent call local (WeatherAgent is a Python object) but demonstrates handoff/coordination.
"""
from dotenv import load_dotenv
from openai import OpenAI
import requests, json, re
import sys

load_dotenv('.env.local')
client = OpenAI()

MCP_URL = 'http://127.0.0.1:8000/weather'

class WeatherAgent:
    system = 'You are WeatherAgent: return short JSON summaries of current weather.'

    def get_weather(self, city: str):
        try:
            r = requests.get(MCP_URL, params={'city': city}, timeout=8)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            return {'error': str(e)}

class TravelAgent:
    system = 'You are TravelAgent: give concise travel advice based on weather.'

    def __init__(self, weather_agent: WeatherAgent):
        self.weather_agent = weather_agent

    def extract_city(self, text: str):
        m = re.search(r"\b(?:in|at|for)\s+([^\?\.!]+)", text, flags=re.I)
        if m:
            return m.group(1).strip()
        m = re.search(r"([A-Za-z ]+),\s*([A-Za-z ]+)", text)
        if m:
            return f"{m.group(1).strip()}, {m.group(2).strip()}"
        # fallback: first capitalized word sequence
        m = re.search(r"([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)", text)
        return m.group(1).strip() if m else None

    def advise(self, user_question: str):
        city = self.extract_city(user_question)
        if not city:
            print('TravelAgent: could not determine city from your question.')
            return

        # Ask WeatherAgent for current weather (agent-to-agent call)
        weather = self.weather_agent.get_weather(city)
        if 'error' in weather:
            print('WeatherAgent error:', weather['error'])
            return

        # Ask the model to craft a short recommendation
        messages = [
            {'role':'system', 'content': self.system},
            {'role':'user', 'content': user_question},
            {'role':'assistant', 'content': json.dumps(weather)}
        ]
        resp = client.chat.completions.create(model='gpt-5', messages=messages)
        try:
            reply = resp.choices[0].message.content
        except Exception:
            reply = str(resp)
        print('TravelAgent:', reply)

if __name__ == '__main__':
    wa = WeatherAgent()
    ta = TravelAgent(wa)

    demo_questions = [
        'Should I visit Paris this weekend?',
        'Is it a good time to go to New York for a picnic?'
    ]

    if len(sys.argv) > 1:
        demo_questions = [' '.join(sys.argv[1:])]

    for q in demo_questions:
        print('\nUser:', q)
        ta.advise(q)
