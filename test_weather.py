"""Simple CLI test: call the local MCP /weather endpoint and print a human-friendly check.
Usage: python test_weather.py Paris
Exits with non-zero status on failure.
"""
import sys
import requests


def main():
    if len(sys.argv) < 2:
        print("Usage: python test_weather.py <city>")
        return 2

    city = " ".join(sys.argv[1:])
    url = "http://127.0.0.1:8000/weather"
    try:
        r = requests.get(url, params={"city": city}, timeout=10)
        r.raise_for_status()
        data = r.json()
    except Exception as e:
        print("FAILED: error calling MCP server:", e)
        try:
            print(r.text)
        except Exception:
            pass
        return 1

    # basic schema checks
    ok = all(k in data for k in ("city", "temp_c", "condition"))
    if not ok:
        print("FAILED: response missing expected keys. Response:", data)
        return 1

    print(f"OK: {data['city']}: {data['temp_c']}°C, {data['condition']}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
