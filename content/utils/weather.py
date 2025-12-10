import requests
from datetime import datetime
from django.core.cache import cache
from django.conf import settings

# WeatherAPI.com configuration
API_KEY = getattr(settings, 'WEATHERAPI_KEY', '51669905e0fc4974b5b131221251012')
BASE_URL = 'http://api.weatherapi.com/v1/current.json'

def get_weather_data(city):
    # Check cache first
    cache_key = f'weather_{city}'
    cached_data = cache.get(cache_key)
    if cached_data:
        return cached_data

    # Make API request if not in cache
    params = {
        'key': API_KEY,
        'q': city,
        'aqi': 'no'
    }
    
    try:
        response = requests.get(BASE_URL, params=params)
        if response.status_code == 200:
            data = response.json()
            weather_info = {
                'temperature': round(data['current']['temp_c'], 1),
                'feels_like': round(data['current']['feelslike_c'], 1),
                'humidity': data['current']['humidity'],
                'description': data['current']['condition']['text'],
                'icon': data['current']['condition']['icon'],
                'wind_speed': round(data['current']['wind_kph'] / 3.6, 1),  # Convert kph to m/s
                'last_updated': data['current']['last_updated']
            }
            # Cache for 30 minutes
            cache.set(cache_key, weather_info, timeout=1800)
            return weather_info
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return None
    
    return None