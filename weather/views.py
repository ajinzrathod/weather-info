import requests
from datetime import datetime, timedelta
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from drf_spectacular.utils import extend_schema, OpenApiParameter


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
        
        # Get location coordinates
        coordinates = self._get_coordinates(pincode)
        if 'error' in coordinates:
            return Response(coordinates, status=coordinates.get('status', 500))
        
        weather_data = self._get_weather_data(coordinates, date_obj)
        if 'error' in weather_data:
            return Response(weather_data, status=weather_data.get('status', 500))
        
        return Response({
            'pincode': pincode,
            'date': date_str,
            'location': coordinates['name'],
            'coordinates': {'latitude': coordinates['lat'], 'longitude': coordinates['lon']},
            'weather': weather_data
        })
    
    def _get_coordinates(self, pincode):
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
    
    def _get_weather_data(self, coordinates, date_obj):
        today = datetime.now().date()
        query_date = date_obj.date()
        days_diff = (query_date - today).days
        
        if days_diff < 0:
            return {'error': 'Historical weather data requires a paid subscription plan.', 'status': 402}
        elif days_diff > 5:
            return {'error': 'Weather forecast beyond 5 days is not available.', 'status': 400}
        
        lat, lon = coordinates['lat'], coordinates['lon']
        endpoint = 'weather' if days_diff == 0 else 'forecast'
        url = f"{settings.OPENWEATHER_BASE_URL}/{endpoint}"
        params = {'lat': lat, 'lon': lon, 'appid': settings.OPENWEATHER_API_KEY, 'units': 'metric'}
        
        try:
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                return {'error': 'Error fetching weather data', 'status': 500}
            
            data = response.json()
            
            if days_diff == 0:
                weather = data
            else:
                forecasts = [f for f in data['list'] 
                            if datetime.fromtimestamp(f['dt']).date() == query_date]
                if not forecasts:
                    return {'error': 'No forecast data available for the requested date', 'status': 404}
                # Find forecast for target date (prefer midday)
                weather = min(forecasts, key=lambda f: abs(datetime.fromtimestamp(f['dt']).hour - 12))
            
            return self._format_weather_data(weather, days_diff == 0)
        except requests.RequestException:
            return {'error': 'Error connecting to weather service', 'status': 500}
    
    def _format_weather_data(self, weather, is_current):
        """Format weather data response."""
        main = weather['main']
        wind = weather['wind']
        weather_info = weather['weather'][0]
        
        result = {
            'temperature': {
                'current': main['temp'],
                'feels_like': main['feels_like'],
                'min': main['temp_min'],
                'max': main['temp_max']
            },
            'humidity': main['humidity'],
            'pressure': main['pressure'],
            'visibility': weather.get('visibility', 'N/A'),
            'wind': {'speed': wind['speed'], 'direction': wind.get('deg', 'N/A')},
            'weather': {
                'main': weather_info['main'],
                'description': weather_info['description'],
                'icon': weather_info['icon']
            },
            'clouds': weather['clouds']['all']
        }
        
        if is_current:
            sys_data = weather['sys']
            result.update({
                'sunrise': datetime.fromtimestamp(sys_data['sunrise']).strftime('%H:%M:%S'),
                'sunset': datetime.fromtimestamp(sys_data['sunset']).strftime('%H:%M:%S')
            })
        else:
            result['precipitation_chance'] = weather.get('pop', 0) * 100
        
        return result
