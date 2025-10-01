from dotenv import load_dotenv
from openai import OpenAI
import requests, json, sys, re

load_dotenv('.env.local')
client = OpenAI()

# city from arg or prompt
user_text = ' '.join(sys.argv[1:]) if len(sys.argv) > 1 else "What's the weather like in Chicago?"

m = re.search(r"\b(?:in|at|for)\s+([A-Za-z ]+?)(?:[\?\.,!]|$)", user_text, flags=re.I)
city = m.group(1).strip() if m else None
if not city:
    print('Could not determine city from input. Usage: python agent.py <city>')
    sys.exit(1)

# call local MCP
try:
    r = requests.get('http://127.0.0.1:8000/weather', params={'city': city}, timeout=8)
    r.raise_for_status()
    weather = r.json()
except Exception as e:
    print('Error calling MCP server:', e)
    try: print('Body:', r.text)
    except: pass
    sys.exit(1)

# ask GPT-5 to craft a short reply
messages = [
    {'role': 'system', 'content': 'You are a concise weather assistant.'},
    {'role': 'user', 'content': user_text},
    {'role': 'assistant', 'content': json.dumps(weather)}
]
resp = client.chat.completions.create(model='gpt-5', messages=messages)
try:
    print(resp.choices[0].message.content)
except Exception:
    print(resp)
