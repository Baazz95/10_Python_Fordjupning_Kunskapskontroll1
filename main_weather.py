import requests
import pyodbc
import logging
import os
from datetime import datetime

## Logging preparation
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_PATH = os.path.join(SCRIPT_DIR, "program.log")

## Path and logging setup
logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)

# Debug - no longer strictly necessary
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)
console_formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
console_handler.setFormatter(console_formatter)
logging.getLogger().addHandler(console_handler)

##SQL Server connection details
SERVER = "MICHAELSPC"
DATABASE = "WeatherDB"
DRIVER = "ODBC Driver 17 for SQL Server"

# Connection string to SQL for Windows Authentication
CONN_STR = f"DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;"

## Weather API details - took Stockholm, and uses Open-Metio, which doesn't need an API key
LAT, LON = 59.3293, 18.0686  # Stockholm
API_URL = f"https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}&current_weather=true"

## Function for fetching weather data.
def fetch_weather():
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        data = response.json()
        current = data["current_weather"]

        weather_data = {
            "temperature": current["temperature"],
            "windspeed": current["windspeed"],
            "weathercode": current["weathercode"],
            "time": current["time"]
        }
        logging.info(f"Weather fetched successfully: {weather_data}")
        return weather_data
    except Exception as e:
        logging.error(f"Failed to fetch weather: {e}")
        print(f"Fetch failed: {e}")
        return None

## Function to insert weather data into the database
def insert_weather_to_db(weather_data):
    try:
        with pyodbc.connect(CONN_STR) as conn:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO WeatherData (RecordTime, TemperatureC, Windspeed, WeatherCode)
                    VALUES (?, ?, ?, ?)
                """, (
                    datetime.fromisoformat(weather_data["time"].replace("Z", "+00:00")),
                    weather_data["temperature"],
                    weather_data["windspeed"],
                    weather_data["weathercode"]
                ))
        logging.info("Weather data inserted successfully.")
        print("Insert successful.")
    except Exception as e:
        logging.error(f"Database insert failed: {e}")
        print(f"Database insert failed: {e}")

## Main
if __name__ == "__main__":
    weather = fetch_weather()
    if weather:
        insert_weather_to_db(weather)
    else:
        print("No weather data to insert.")
