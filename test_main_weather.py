## Unit tests for main_weather.py
import unittest
from unittest.mock import patch, MagicMock
from main_weather import fetch_weather, insert_weather_to_db

## Mock database connection so that no real DB necessary
class TestWeatherFunctions(unittest.TestCase):

    @patch("main_weather.requests.get")
    def test_fetch_weather_mocked(self, mock_get):
        # Mock API response
        mock_get.return_value.json.return_value = {
            "current_weather": {
                "temperature": 20,
                "windspeed": 5,
                "weathercode": 1,
                "time": "2025-09-01T12:00"
            }
        }
        mock_get.return_value.raise_for_status = lambda: None

        data = fetch_weather()
        self.assertEqual(data["temperature"], 20)
        self.assertEqual(data["windspeed"], 5)
        self.assertEqual(data["weathercode"], 1)
        self.assertEqual(data["time"], "2025-09-01T12:00")

    def test_insert_weather_raises_exception_on_bad_data(self):
        # Mock database connection
        mock_conn = MagicMock()
        bad_data = {
            "temperature": None,
            "windspeed": "fast",
            "weathercode": "sunny",
            "time": "invalid"
        }
        
        with self.assertRaises(Exception):
            insert_weather_to_db(bad_data, conn=mock_conn)

if __name__ == "__main__":
    unittest.main()
