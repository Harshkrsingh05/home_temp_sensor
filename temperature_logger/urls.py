from django.urls import path
from . import views

app_name = 'temperature_logger'

urlpatterns = [
    # API endpoints
    path('api/temperature/', views.TemperatureReadingListCreateView.as_view(), name='temperature-list-create'),
    path('api/temperature/<int:pk>/', views.TemperatureReadingDetailView.as_view(), name='temperature-detail'),
    path('api/temperature/stats/', views.temperature_stats, name='temperature-stats'),
    path('api/temperature/chart/', views.chart_data, name='temperature-chart'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
]
