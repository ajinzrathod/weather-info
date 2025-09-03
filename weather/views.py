import requests
from datetime import datetime, timedelta
from django.conf import settings
from django.utils import timezone
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter
from .models import Location, WeatherCache


class WeatherAPIView(APIView):
    """API endpoint to get weather information for a specific pincode and date."""
    
    @extend_schema(
        summary="Get Weather Information",
        description="Retrieve weather information for a specific pincode and date.",
        parameters=[
            OpenApiParameter(name='pincode', description='Pincode of the location', required=True, type=str),
            OpenApiParameter(name='date', description='Date in YYYY-MM-DD format', required=True, type=str),
        ]
    )
    def get(self, request):
        pincode = request.query_params.get('pincode')
        date_str = request.query_params.get('date')
        
        if not pincode or not date_str:
            return Response({'error': 'Both pincode and date parameters are required'}, status=400)
        
        try:
            date_obj = datetime.strptime(date_str, '%Y-%m-%d')
        except ValueError:
            return Response({'error': 'Invalid date format. Use YYYY-MM-DD'}, status=400)
        
        location = self._get_or_create_location(pincode)
        if isinstance(location, dict) and 'error' in location:
            return Response(location, status=location.get('status', 500))
        
        weather_data = self._get_cached_weather_data(location, date_obj)
        if 'error' in weather_data:
            return Response(weather_data, status=weather_data.get('status', 500))
        
        return Response({
            'pincode': pincode,
            'date': date_str,
            'location_name': location.name,
            'latitude': location.latitude,
            'longitude': location.longitude,
            **weather_data
        })
    
    def _get_or_create_location(self, pincode):
        try:
            location = Location.objects.get(pincode=pincode)
            return location
        except Location.DoesNotExist:
            coordinates = self._fetch_coordinates_from_api(pincode)
            if 'error' in coordinates:
                return coordinates
            
            location = Location.objects.create(
                pincode=pincode,
                name=coordinates['name'],
                latitude=coordinates['lat'],
                longitude=coordinates['lon']
            )
            return location
    
    def _fetch_coordinates_from_api(self, pincode):
        url = f"{settings.OPENWEATHER_BASE_URL.replace('/data/2.5', '/geo/1.0')}/zip"
        params = {'zip': f"{pincode},IN", 'appid': settings.OPENWEATHER_API_KEY}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code == 404:
                return {'error': f'Location not found for pincode: {pincode}', 'status': 404}
            if response.status_code != 200:
                return {'error': 'Error fetching location data', 'status': 500}
            return response.json()
        except requests.RequestException:
            return {'error': 'Error connecting to weather service', 'status': 500}
    
    def _get_cached_weather_data(self, location, date_obj):
        today = datetime.now().date()
        query_date = date_obj.date()
        days_diff = (query_date - today).days
        
        if days_diff < 0:
            return {'error': 'Historical weather data requires a paid subscription plan.', 'status': 402}
        elif days_diff > 5:
            return {'error': 'Weather forecast beyond 5 days is not available.', 'status': 400}
        
        is_current = days_diff == 0
        
        try:
            cached_weather = WeatherCache.objects.get(location=location, date=query_date)
            if not cached_weather.is_stale():
                return cached_weather.to_dict()
            else:
                cached_weather.delete()
        except WeatherCache.DoesNotExist:
            pass
        
        weather_data = self._fetch_weather_from_api(location, date_obj, is_current)
        if 'error' in weather_data:
            return weather_data
        
        self._cache_weather_data(location, query_date, weather_data, is_current)
        
        return weather_data
    
    def _fetch_weather_from_api(self, location, date_obj, is_current):
        query_date = date_obj.date()
        endpoint = 'weather' if is_current else 'forecast'
        url = f"{settings.OPENWEATHER_BASE_URL}/{endpoint}"
        params = {
            'lat': location.latitude, 
            'lon': location.longitude, 
            'appid': settings.OPENWEATHER_API_KEY, 
            'units': 'metric'
        }
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                return {'error': 'Error fetching weather data', 'status': 500}
            
            data = response.json()
            
            if is_current:
                weather = data
            else:
                forecasts = [f for f in data['list'] 
                            if datetime.fromtimestamp(f['dt']).date() == query_date]
                if not forecasts:
                    return {'error': 'No forecast data available for the requested date', 'status': 404}
                # Find forecast for target date (prefer midday)
                weather = min(forecasts, key=lambda f: abs(datetime.fromtimestamp(f['dt']).hour - 12))
            
            return self._format_weather_data(weather, is_current)
        except requests.RequestException:
            return {'error': 'Error connecting to weather service', 'status': 500}
    
    def _cache_weather_data(self, location, date, weather_data, is_current):
        try:
            cache_data = {
                'location': location,
                'date': date,
                'is_current_weather': is_current,
                'temperature_current': weather_data['temperature_current'],
                'temperature_feels_like': weather_data['temperature_feels_like'],
                'temperature_min': weather_data['temperature_min'],
                'temperature_max': weather_data['temperature_max'],
                'humidity': weather_data['humidity'],
                'pressure': weather_data['pressure'],
                'wind_speed': weather_data['wind_speed'],
                'weather_main': weather_data['weather_main'],
                'weather_description': weather_data['weather_description'],
                'weather_icon': weather_data['weather_icon'],
                'clouds': weather_data['clouds'],
            }
            
            WeatherCache.objects.create(**cache_data)
        except Exception as e:
            # If caching fails, I continue without caching (So I don't break the API to show results)
            print(f"Failed to cache weather data: {e}")
    
    def _format_weather_data(self, weather):
        """Format weather data response."""
        main = weather['main']
        wind = weather['wind']
        weather_info = weather['weather'][0]
        
        return {
            'temperature_current': main['temp'],
            'temperature_feels_like': main['feels_like'],
            'temperature_min': main['temp_min'],
            'temperature_max': main['temp_max'],
            'humidity': main['humidity'],
            'pressure': main['pressure'],
            'wind_speed': wind['speed'],
            'weather_main': weather_info['main'],
            'weather_description': weather_info['description'],
            'weather_icon': weather_info['icon'],
            'clouds': weather['clouds']['all']
        }
