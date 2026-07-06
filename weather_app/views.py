import logging
from datetime import datetime

from django.conf import settings
from django.core.cache import cache
from django.shortcuts import render

from .models import SearchHistory
from .services import fetch_weather, parse_weather_data, WeatherAPIError

logger = logging.getLogger("weather_app")


def index(request):
    context = {}
    city = request.GET.get("city", "").strip()

    # Always show last 10 searches in the sidebar/history list
    context["history"] = SearchHistory.objects.all()[:10]

    if city:
        cache_key = f"weather_{city.lower()}"
        cached_data = cache.get(cache_key)

        if cached_data:
            logger.debug(f"Cache HIT for city='{city}'")
            weather_data = cached_data
            weather_data["from_cache"] = True
        else:
            logger.debug(f"Cache MISS for city='{city}' — calling API")
            try:
                raw_data = fetch_weather(city, settings.WEATHER_API_KEY)
                weather_data = parse_weather_data(raw_data)
                weather_data["from_cache"] = False

                # Cache the parsed result
                cache.set(cache_key, weather_data, settings.WEATHER_CACHE_TIMEOUT_SECONDS)

                # Save to search history
                SearchHistory.objects.create(
                    city=weather_data["city"],
                    country=weather_data["country"],
                    temperature_celsius=weather_data["temperature_celsius"],
                    condition=weather_data["condition_main"],
                )

                # Keep only the last 10 records — delete older ones
                old_ids = SearchHistory.objects.all().values_list("id", flat=True)[10:]
                if old_ids:
                    SearchHistory.objects.filter(id__in=list(old_ids)).delete()

                # Refresh history list after saving new entry
                context["history"] = SearchHistory.objects.all()[:10]

            except WeatherAPIError as e:
                context["error_message"] = str(e)
                weather_data = None

        if "error_message" not in context:
            weather_data["last_updated"] = datetime.now().strftime("%d %b %Y, %I:%M %p")
            context["weather"] = weather_data
            context["theme"] = weather_data["theme"]

        context["searched_city"] = city

    return render(request, "weather_app/index.html", context)