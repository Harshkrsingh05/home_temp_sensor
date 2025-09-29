from django.contrib import admin
from .models import TemperatureReading


@admin.register(TemperatureReading)
class TemperatureReadingAdmin(admin.ModelAdmin):
    """
    Admin interface for TemperatureReading model
    """
    list_display = ['device_id', 'temperature', 'humidity', 'location', 'timestamp']
    list_filter = ['device_id', 'location', 'timestamp']
    search_fields = ['device_id', 'location']
    readonly_fields = ['timestamp']
    ordering = ['-timestamp']
    
    fieldsets = (
        (None, {
            'fields': ('device_id', 'temperature', 'humidity', 'location')
        }),
        ('Metadata', {
            'fields': ('timestamp',),
            'classes': ('collapse',)
        }),
    )
