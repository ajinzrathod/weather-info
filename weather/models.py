from django.db import models
from django.utils import timezone
from datetime import timedelta


class Location(models.Model):
    pincode = models.CharField(max_length=10, unique=True, db_index=True)
    name = models.CharField(max_length=100)
    latitude = models.FloatField()
    longitude = models.FloatField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'weather_location'
        
    def __str__(self):
        return f"{self.pincode} - {self.name}"


class WeatherCache(models.Model):
    location = models.ForeignKey(Location, on_delete=models.CASCADE, related_name='weather_cache')
    date = models.DateField(db_index=True)
    is_current_weather = models.BooleanField(default=False)
    
    temperature_current = models.FloatField()
    temperature_feels_like = models.FloatField()
    temperature_min = models.FloatField()
    temperature_max = models.FloatField()
    humidity = models.IntegerField()
    pressure = models.IntegerField()
    wind_speed = models.FloatField()
    weather_main = models.CharField(max_length=50)
    weather_description = models.CharField(max_length=100)
    weather_icon = models.CharField(max_length=10)
    clouds = models.IntegerField()
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'weather_cache'
        unique_together = ['location', 'date']
        indexes = [
            models.Index(fields=['location', 'date']),
            models.Index(fields=['date', 'is_current_weather']),
        ]
    
    def is_stale(self):
        if self.is_current_weather:
            return self.updated_at < timezone.now() - timedelta(minutes=30)
        else:
            return self.updated_at < timezone.now() - timedelta(hours=6)
    
    def to_dict(self):
        return {
            'temperature_current': self.temperature_current,
            'temperature_feels_like': self.temperature_feels_like,
            'temperature_min': self.temperature_min,
            'temperature_max': self.temperature_max,
            'humidity': self.humidity,
            'pressure': self.pressure,
            'wind_speed': self.wind_speed,
            'weather_main': self.weather_main,
            'weather_description': self.weather_description,
            'weather_icon': self.weather_icon,
            'clouds': self.clouds
        }
    
    def __str__(self):
        return f"{self.location.pincode} - {self.date} ({'Current' if self.is_current_weather else 'Forecast'})"
