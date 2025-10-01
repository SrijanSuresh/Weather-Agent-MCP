from fastapi import FastAPI, HTTPException
from dotenv import load_dotenv
import requests
import os

load_dotenv(".env.local")
app = FastAPI()

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")


@app.get("/weather")
def get_weather(city: str):
    if not OPENWEATHER_API_KEY:
        raise HTTPException(status_code=500, detail="OpenWeather API key not configured")

    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {"q": city, "appid": OPENWEATHER_API_KEY, "units": "metric"}

    try:
        r = requests.get(url, params=params, timeout=8)
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"Error contacting OpenWeather: {e}")

    if r.status_code != 200:
        # forward useful info to caller
        raise HTTPException(status_code=502, detail=f"OpenWeather returned {r.status_code}: {r.text}")

    try:
        data = r.json()
        return {
            "city": city,
            "temp_c": data["main"]["temp"],
            "condition": data["weather"][0]["description"]
        }
    except (ValueError, KeyError) as e:
        raise HTTPException(status_code=502, detail=f"Invalid data from OpenWeather: {e}")
