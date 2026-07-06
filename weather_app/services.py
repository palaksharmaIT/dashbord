import logging
import requests

logger = logging.getLogger("weather_app")

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"


class WeatherAPIError(Exception):
    """Raised when the weather API call fails or the city is invalid."""
    pass


def fetch_weather(city, api_key):
    """
    Calls OpenWeatherMap API and returns raw JSON data.
    Raises WeatherAPIError with a user-friendly message on failure.
    """
    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",  # asks API to return Celsius directly
    }

    try:
        response = requests.get(OPENWEATHER_URL, params=params, timeout=5)
    except requests.exceptions.Timeout:
        logger.error(f"Timeout while fetching weather for city='{city}'")
        raise WeatherAPIError("The weather service took too long to respond. Please try again.")
    except requests.exceptions.ConnectionError:
        logger.error(f"Connection error while fetching weather for city='{city}'")
        raise WeatherAPIError("Could not connect to the weather service. Please check your internet connection.")
    except requests.exceptions.RequestException as e:
        logger.error(f"Unexpected request error for city='{city}': {e}")
        raise WeatherAPIError("Something went wrong while fetching weather data.")

    if response.status_code == 404:
        logger.warning(f"City not found: '{city}'")
        raise WeatherAPIError(f"City '{city}' not found. Please check the spelling and try again.")

    if response.status_code == 401:
        logger.error("Invalid or inactive API key used.")
        raise WeatherAPIError("Weather service authentication failed. Please try again later.")

    if response.status_code != 200:
        logger.error(f"Unexpected status code {response.status_code} for city='{city}'")
        raise WeatherAPIError("The weather service returned an unexpected error. Please try again later.")

    try:
        data = response.json()
    except ValueError:
        logger.error(f"Invalid JSON response for city='{city}'")
        raise WeatherAPIError("Received an invalid response from the weather service.")

    return data


def get_smart_recommendation(temp_celsius, condition_main):
    """
    Returns a friendly, actionable recommendation based on temperature and condition.
    """
    condition_lower = condition_main.lower()

    if "rain" in condition_lower or "drizzle" in condition_lower or "thunderstorm" in condition_lower:
        return "Bring an umbrella! ☔"
    if "snow" in condition_lower:
        return "Wear boots and bundle up! ❄️"
    if temp_celsius < 15:
        return "Pack a jacket! 🧥"
    if temp_celsius > 35:
        return "Stay hydrated, it's hot out there! 🥵"
    return "Enjoy the weather! 🌤️"


def get_theme(condition_main):
    """
    Returns a theme keyword used by the template for dynamic background styling.
    """
    condition_lower = condition_main.lower()

    if "rain" in condition_lower or "drizzle" in condition_lower or "thunderstorm" in condition_lower:
        return "rainy"
    if "snow" in condition_lower:
        return "snowy"
    if "cloud" in condition_lower:
        return "cloudy"
    if "clear" in condition_lower:
        return "sunny"
    return "default"


def parse_weather_data(raw_data):
    """
    Extracts and structures the fields we care about from the raw API response.
    """
    city_name = raw_data.get("name", "Unknown")
    country = raw_data.get("sys", {}).get("country", "")
    temp_celsius = raw_data.get("main", {}).get("temp")
    humidity = raw_data.get("main", {}).get("humidity")
    weather_list = raw_data.get("weather", [{}])
    condition_main = weather_list[0].get("main", "Unknown")
    condition_description = weather_list[0].get("description", "").title()
    icon_code = weather_list[0].get("icon", "01d")
    icon_url = f"https://openweathermap.org/img/wn/{icon_code}@2x.png"

    return {
        "city": city_name,
        "country": country,
        "temperature_celsius": round(temp_celsius, 1) if temp_celsius is not None else None,
        "temperature_fahrenheit": round((temp_celsius * 9 / 5) + 32, 1) if temp_celsius is not None else None,
        "humidity": humidity,
        "condition_main": condition_main,
        "condition_description": condition_description,
        "icon_url": icon_url,
        "recommendation": get_smart_recommendation(temp_celsius, condition_main),
        "theme": get_theme(condition_main),
    }