from django.db import models
from datetime import datetime


class TemperatureReading(models.Model):
    """
    Model to store temperature readings from IoT devices
    """
    device_id = models.CharField(max_length=50, help_text="Unique identifier for the IoT device")
    temperature = models.FloatField(help_text="Temperature reading in Celsius")
    humidity = models.FloatField(null=True, blank=True, help_text="Humidity reading in percentage")
    location = models.CharField(max_length=100, default="Unknown", help_text="Location of the sensor")
    timestamp = models.DateTimeField(auto_now_add=True, help_text="When the reading was recorded")
    
    class Meta:
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['device_id']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"{self.device_id} - {self.temperature}°C at {self.timestamp}"
    
    @property
    def temperature_fahrenheit(self):
        """Convert temperature to Fahrenheit"""
        return (self.temperature * 9/5) + 32
