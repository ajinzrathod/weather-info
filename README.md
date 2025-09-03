# Weather Information API

A Django REST API that provides weather information for a specific pincode and date using OpenWeatherMap API.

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
curl "http://127.0.0.1:8000/api/weather/?pincode=411014&date=2025-09-03"
```

**Response:**
```json
{
  "pincode": "411014",
  "date": "2025-09-03",
  "location": "Pune",
  "coordinates": {"latitude": 18.5685, "longitude": 73.9158},
  "weather": {
    "temperature": {"current": 25.5, "feels_like": 26.1, "min": 23.2, "max": 27.8},
    "humidity": 78,
    "pressure": 1013,
    "wind": {"speed": 3.5, "direction": 180},
    "weather": {"main": "Clear", "description": "clear sky", "icon": "01d"}
  }
}
```

## API Documentation

- **Swagger UI:** http://127.0.0.1:8000/api/docs/
- **ReDoc:** http://127.0.0.1:8000/api/redoc/

## Notes

- **Today**: Current weather with sunrise/sunset
- **1-5 days future**: Weather forecast
- **Past dates**: Returns 402 error (requires paid plan)
- **>5 days future**: Returns 400 error (not available)
