from django.shortcuts import render
from django.http import JsonResponse
from django.db.models import Avg, Min, Max, Count
from rest_framework import generics, status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import datetime, timedelta
from django.utils import timezone

from .models import TemperatureReading
from .serializers import TemperatureReadingSerializer, TemperatureStatsSerializer


class TemperatureReadingListCreateView(generics.ListCreateAPIView):
    """
    API endpoint for listing and creating temperature readings
    """
    queryset = TemperatureReading.objects.all()
    serializer_class = TemperatureReadingSerializer
    
    def get_queryset(self):
        """
        Optionally filter readings by device_id or date range
        """
        queryset = TemperatureReading.objects.all()
        
        device_id = self.request.query_params.get('device_id')
        if device_id:
            queryset = queryset.filter(device_id=device_id)
        
        # Filter by date range (last N hours)
        hours = self.request.query_params.get('hours')
        if hours:
            try:
                hours_ago = timezone.now() - timedelta(hours=int(hours))
                queryset = queryset.filter(timestamp__gte=hours_ago)
            except ValueError:
                pass
        
        return queryset.order_by('-timestamp')


class TemperatureReadingDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    API endpoint for retrieving, updating or deleting a temperature reading
    """
    queryset = TemperatureReading.objects.all()
    serializer_class = TemperatureReadingSerializer


@api_view(['GET'])
def temperature_stats(request):
    """
    Get temperature statistics
    """
    device_id = request.query_params.get('device_id')
    hours = request.query_params.get('hours', 24)
    
    # Filter queryset
    queryset = TemperatureReading.objects.all()
    
    if device_id:
        queryset = queryset.filter(device_id=device_id)
    
    try:
        hours_ago = timezone.now() - timedelta(hours=int(hours))
        queryset = queryset.filter(timestamp__gte=hours_ago)
    except ValueError:
        pass
    
    # Calculate statistics
    stats = queryset.aggregate(
        avg_temperature=Avg('temperature'),
        min_temperature=Min('temperature'),
        max_temperature=Max('temperature'),
        total_readings=Count('id'),
        device_count=Count('device_id', distinct=True)
    )
    
    # Handle case where no data exists
    if stats['avg_temperature'] is None:
        stats = {
            'avg_temperature': 0,
            'min_temperature': 0,
            'max_temperature': 0,
            'total_readings': 0,
            'device_count': 0
        }
    
    serializer = TemperatureStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
def chart_data(request):
    """
    Get temperature data formatted for Chart.js
    """
    device_id = request.query_params.get('device_id')
    hours = request.query_params.get('hours', 24)
    
    # Filter queryset
    queryset = TemperatureReading.objects.all()
    
    if device_id:
        queryset = queryset.filter(device_id=device_id)
    
    try:
        hours_ago = timezone.now() - timedelta(hours=int(hours))
        queryset = queryset.filter(timestamp__gte=hours_ago)
    except ValueError:
        pass
    
    # Get readings ordered by timestamp
    readings = queryset.order_by('timestamp')[:100]  # Limit to last 100 readings
    
    # Format data for Chart.js
    chart_data = {
        'labels': [reading.timestamp.strftime('%H:%M') for reading in readings],
        'datasets': [
            {
                'label': 'Temperature (°C)',
                'data': [reading.temperature for reading in readings],
                'borderColor': 'rgb(75, 192, 192)',
                'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                'tension': 0.1
            }
        ]
    }
    
    if readings and readings[0].humidity is not None:
        chart_data['datasets'].append({
            'label': 'Humidity (%)',
            'data': [reading.humidity for reading in readings],
            'borderColor': 'rgb(255, 99, 132)',
            'backgroundColor': 'rgba(255, 99, 132, 0.2)',
            'tension': 0.1,
            'yAxisID': 'y1'
        })
    
    return Response(chart_data)


def dashboard(request):
    """
    Render the dashboard template
    """
    return render(request, 'dashboard.html')
