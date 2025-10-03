from dotenv import load_dotenv
from openai import OpenAI
import requests, json, sys, re

load_dotenv('.env.local')
client = OpenAI()


# Interactive chat loop
messages = [
    {'role': 'system', 'content': 'You are a concise weather assistant.'}
]

print("Weather chat! Type your question (or 'exit' to quit):")
while True:
    try:
        user_text = input('You: ').strip()
    except (EOFError, KeyboardInterrupt):
        print('\nGoodbye!')
        break
    if not user_text or user_text.lower() in {'exit', 'quit'}:
        print('Goodbye!')
        break
    messages.append({'role': 'user', 'content': user_text})

    # extract city with multiple fallbacks
    def extract_city(text, history):
        # 1) prepositions: in/at/for
        m = re.search(r"\b(?:in|at|for)\s+([^\?\.,!]+)", text, flags=re.I)
        if m:
            return m.group(1).strip()
        # 2) comma form: "City, Country"
        m = re.search(r"([A-Za-z ]+?),\s*([A-Za-z ]+)$", text.strip())
        if m:
            return f"{m.group(1).strip()}, {m.group(2).strip()}"
        # 3) single-token city like "Paris" or "London"
        if re.fullmatch(r"[A-Za-z ]{2,50}", text.strip()):
            return text.strip()
        # 4) look for clarifying assistant message above (e.g., "Do you mean Paris, France?")
        for msg in reversed(history[:-1]):
            if msg.get('role') == 'assistant':
                t = msg.get('content','')
                m = re.search(r"do you mean\s+([^\?\.!]+)", t, flags=re.I)
                if m:
                    return m.group(1).strip()
                m = re.search(r"([A-Za-z ]+?,\s*[A-Za-z ]+)", t)
                if m:
                    return m.group(1).strip()
        return None

    city = extract_city(user_text, messages)
    if not city:
        print("Could not determine city from input. Try e.g. 'What's the weather in Paris?' or 'Paris, France'")
        messages.pop()  # remove last user message
        continue

    # call local MCP
    try:
        r = requests.get('http://127.0.0.1:8000/weather', params={'city': city}, timeout=8)
        r.raise_for_status()
        weather = r.json()
    except Exception as e:
        print('Error calling MCP server:', e)
        try: print('Body:', r.text)
        except: pass
        messages.pop()  # remove last user message
        continue

    # ask GPT-5 to craft a reply
    messages.append({'role': 'assistant', 'content': json.dumps(weather)})
    resp = client.chat.completions.create(model='gpt-5', messages=messages)
    reply = resp.choices[0].message.content if hasattr(resp.choices[0].message, 'content') else resp.choices[0].message.get('content')
    print('Bot:', reply)
    messages.append({'role': 'assistant', 'content': reply})
