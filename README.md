# Weather Information API

A Django REST API that provides weather information for a specific pincode and date using OpenWeatherMap API with intelligent caching.

## Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment Variables**
   Create a `.env` file with your OpenWeatherMap API key:
   ```
   OPENWEATHER_API_KEY=your_api_key_here
   ```

3. **Run migrations and start server**
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```

## API Usage

**Endpoint:** `GET /api/weather/`

**Parameters:**
- `pincode` (required): Indian pincode (e.g., "411014")
- `date` (required): Date in YYYY-MM-DD format

**Example:**
```bash
curl "http://127.0.0.1:8000/api/weather/?pincode=370205&date=2025-09-03"
```
*Note: Use today's date or future dates (up to 5 days). Past dates will return an error.*

**Response:**
```json
{
    "pincode": "370205",
    "date": "2025-09-03",
    "location_name": "Adipur",
    "latitude": 23.0717,
    "longitude": 70.0895,
    "temperature_current": 28.43,
    "temperature_feels_like": 30.78,
    "temperature_min": 28.43,
    "temperature_max": 28.43,
    "humidity": 65,
    "pressure": 1005,
    "wind_speed": 6.6,
    "weather_main": "Clouds",
    "weather_description": "scattered clouds",
    "weather_icon": "03n",
    "clouds": 30
}
```

## Features

- **Smart Caching**: Location and weather data cached to reduce API calls
- **Flat JSON Response**: Clean, simple response structure
- **Admin Interface**: View cached data at `/admin/`

## API Documentation

- **Swagger UI:** http://127.0.0.1:8000/api/docs/
- **ReDoc:** http://127.0.0.1:8000/api/redoc/

## Notes

- **Today**: Current weather data
- **1-5 days future**: Weather forecast
- **Past dates**: Returns 402 error (requires paid plan)
- **>5 days future**: Returns 400 error (not available)
- **Caching**: Locations cached permanently, weather cached 30min (current) / 6hrs (forecast)
