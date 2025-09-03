from django.contrib import admin
from .models import Location, WeatherCache


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ['pincode', 'name', 'latitude', 'longitude', 'created_at']
    list_filter = ['created_at', 'updated_at']
    search_fields = ['pincode', 'name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Location Info', {
            'fields': ('pincode', 'name')
        }),
        ('Coordinates', {
            'fields': ('latitude', 'longitude')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )


@admin.register(WeatherCache)
class WeatherCacheAdmin(admin.ModelAdmin):
    list_display = [
        'location_name', 'date', 'is_current_weather', 
        'temperature_current', 'weather_main', 'is_stale_status', 'updated_at'
    ]
    list_filter = [
        'is_current_weather', 'date', 'weather_main', 'created_at', 'updated_at'
    ]
    search_fields = ['location__name', 'weather_description']
    readonly_fields = ['created_at', 'updated_at', 'is_stale_status']
    ordering = ['-updated_at']
    date_hierarchy = 'date'
    
    fieldsets = (
        ('Basic Info', {
            'fields': ('location', 'date', 'is_current_weather')
        }),
        ('Temperature', {
            'fields': ('temperature_current', 'temperature_feels_like', 'temperature_min', 'temperature_max')
        }),
        ('Weather Conditions', {
            'fields': ('weather_main', 'weather_description', 'weather_icon', 'clouds')
        }),
        ('Atmospheric Data', {
            'fields': ('humidity', 'pressure'),
            'classes': ('collapse',)
        }),
        ('Wind Data', {
            'fields': ('wind_speed',),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'is_stale_status'),
            'classes': ('collapse',)
        })
    )
    
    def location_name(self, obj):
        return obj.location.name
    location_name.short_description = 'Location'
    location_name.admin_order_field = 'location__name'
    
    def is_stale_status(self, obj):
        """Display if cache is stale."""
        return "Stale" if obj.is_stale() else "Fresh"
    is_stale_status.short_description = 'Cache Status'
    
    def get_queryset(self, request):
        """Optimize queries by selecting related location."""
        return super().get_queryset(request).select_related('location')
