# Smart Home Temperature Logger

An IoT-based temperature monitoring system built with Django, MongoDB, and ESP8266/ESP32.

## Features
- REST API for receiving temperature data from IoT devices
- MongoDB integration for data storage
- Real-time dashboard with Chart.js visualizations
- Python script for simulating IoT device data

## Setup Instructions

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up MongoDB connection in `.env` file

3. Run migrations and start the server:
```bash
python manage.py migrate
python manage.py runserver
```

4. Access the dashboard at: http://localhost:8000/dashboard/

## API Endpoints
- POST `/api/temperature/` - Submit temperature readings
- GET `/api/temperature/` - Retrieve temperature data

## Project Structure
```
SmartHome/
├── smarthome_project/      # Django project
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── temperature_logger/     # Django app
│   ├── models.py
│   ├── views.py
│   ├── urls.py
│   └── serializers.py
├── templates/             # HTML templates
├── static/               # CSS, JS files
├── simulate_iot.py       # IoT simulation script
└── requirements.txt
```
