from rest_framework import serializers
from .models import TemperatureReading


class TemperatureReadingSerializer(serializers.ModelSerializer):
    """
    Serializer for TemperatureReading model
    """
    temperature_fahrenheit = serializers.ReadOnlyField()
    
    class Meta:
        model = TemperatureReading
        fields = [
            'id',
            'device_id', 
            'temperature',
            'temperature_fahrenheit',
            'humidity',
            'location',
            'timestamp'
        ]
        read_only_fields = ['id', 'timestamp', 'temperature_fahrenheit']
    
    def validate_temperature(self, value):
        """
        Validate temperature is within reasonable range
        """
        if value < -50 or value > 80:
            raise serializers.ValidationError(
                "Temperature must be between -50°C and 80°C"
            )
        return value
    
    def validate_humidity(self, value):
        """
        Validate humidity is within valid range
        """
        if value is not None and (value < 0 or value > 100):
            raise serializers.ValidationError(
                "Humidity must be between 0% and 100%"
            )
        return value


class TemperatureStatsSerializer(serializers.Serializer):
    """
    Serializer for temperature statistics
    """
    avg_temperature = serializers.FloatField()
    min_temperature = serializers.FloatField()
    max_temperature = serializers.FloatField()
    total_readings = serializers.IntegerField()
    device_count = serializers.IntegerField()
