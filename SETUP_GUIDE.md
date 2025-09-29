# Smart Home Temperature Logger - Setup Guide

## Project Overview

This is a complete IoT-based Smart Home Temperature Logger system with the following components:

### 🏗️ Architecture
- **Backend**: Django REST API with SQLite database (easily switchable to MongoDB)
- **Frontend**: Bootstrap-based dashboard with Chart.js for real-time data visualization
- **IoT Simulation**: Python script to simulate ESP8266/ESP32 devices with DHT sensors
- **Database**: SQLite (development) with MongoDB support for production

## 📁 Project Structure

```
SmartHome/
├── 📂 smarthome_project/          # Django project configuration
│   ├── settings.py               # Main settings with MongoDB configuration
│   ├── urls.py                   # URL routing
│   └── wsgi.py                   # WSGI configuration
├── 📂 temperature_logger/         # Django app for temperature logging
│   ├── models.py                 # TemperatureReading model
│   ├── views.py                  # API views and dashboard
│   ├── serializers.py            # DRF serializers
│   ├── urls.py                   # App URL patterns
│   └── admin.py                  # Django admin configuration
├── 📂 templates/                 # HTML templates
│   └── dashboard.html            # Main dashboard template
├── 📂 static/                    # Static files (CSS, JS)
├── 🐍 simulate_iot.py            # IoT device simulator
├── 🐍 add_sample_data.py         # Sample data generator
├── 📋 requirements.txt           # Python dependencies
├── 🔧 .env                       # Environment variables
└── 📖 README.md                  # Project documentation
```

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Environment
Copy `.env.example` to `.env` and configure:
```
DEBUG=True
SECRET_KEY=your-secret-key-here
MONGODB_NAME=smarthome_db
MONGODB_HOST=localhost
MONGODB_PORT=27017
```

### 3. Setup Database
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 4. Start the Server
```bash
python manage.py runserver
```

### 5. Access the Dashboard
- **Dashboard**: http://localhost:8000/dashboard/
- **API**: http://localhost:8000/api/temperature/
- **Admin**: http://localhost:8000/admin/

## 📡 API Endpoints

### REST API
- `POST /api/temperature/` - Submit temperature readings
- `GET /api/temperature/` - Retrieve temperature data
- `GET /api/temperature/<id>/` - Get specific reading
- `GET /api/temperature/stats/` - Get statistics
- `GET /api/temperature/chart/` - Get Chart.js formatted data

### Query Parameters
- `device_id` - Filter by device ID
- `hours` - Filter by time range (last N hours)

### Example API Usage

**Submit a reading:**
```bash
curl -X POST http://localhost:8000/api/temperature/ \
  -H "Content-Type: application/json" \
  -d '{
    "device_id": "ESP32_001",
    "temperature": 23.5,
    "humidity": 45.2,
    "location": "Living Room"
  }'
```

**Get readings:**
```bash
curl "http://localhost:8000/api/temperature/?device_id=ESP32_001&hours=24"
```

## 🤖 IoT Device Simulation

### Run Continuous Simulation
```bash
python simulate_iot.py --continuous --interval 30
```

### Send Single Reading
```bash
python simulate_iot.py --single --device-id ESP32_001 --location "Kitchen"
```

### Send Test Data
```bash
python simulate_iot.py --test 10
```

### Add Sample Historical Data
```bash
python add_sample_data.py
```

## 🎨 Dashboard Features

- **Real-time Temperature Charts** with Chart.js
- **Statistics Cards** showing current and average temperatures
- **Device Management** with filtering by device ID
- **Time Range Selection** (1 hour to 7 days)
- **Auto-refresh** every 30 seconds
- **Responsive Design** with Bootstrap 5
- **Recent Readings Table** with device details

## 📊 Database Schema

### TemperatureReading Model
```python
{
    "id": "Auto-incrementing primary key",
    "device_id": "Unique device identifier",
    "temperature": "Temperature in Celsius",
    "humidity": "Humidity percentage (optional)",
    "location": "Physical location of sensor",
    "timestamp": "When reading was recorded"
}
```

## 🔧 Configuration Options

### Environment Variables
- `DEBUG` - Enable/disable debug mode
- `SECRET_KEY` - Django secret key
- `MONGODB_NAME` - MongoDB database name
- `MONGODB_HOST` - MongoDB host
- `MONGODB_PORT` - MongoDB port

### MongoDB Setup (Production)
To switch to MongoDB in production:

1. Install MongoDB
2. Update `settings.py` to use djongo or pymongo
3. Configure MongoDB connection in `.env`

## 🛠️ Development Commands

### Create Django App
```bash
python manage.py startapp app_name
```

### Make Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Collect Static Files
```bash
python manage.py collectstatic
```

### Run Tests
```bash
python manage.py test
```

## 📱 IoT Device Integration

### ESP8266/ESP32 Code Example
```cpp
#include <WiFi.h>
#include <HTTPClient.h>
#include <DHT.h>

const char* ssid = "your_wifi";
const char* password = "your_password";
const char* serverURL = "http://your-server.com/api/temperature/";

DHT dht(2, DHT22);

void setup() {
  WiFi.begin(ssid, password);
  dht.begin();
}

void loop() {
  float temp = dht.readTemperature();
  float humidity = dht.readHumidity();
  
  HTTPClient http;
  http.begin(serverURL);
  http.addHeader("Content-Type", "application/json");
  
  String json = "{\"device_id\":\"ESP32_001\",\"temperature\":" + 
                String(temp) + ",\"humidity\":" + String(humidity) + 
                ",\"location\":\"Living Room\"}";
  
  int responseCode = http.POST(json);
  http.end();
  
  delay(30000); // Wait 30 seconds
}
```

## 🔒 Security Considerations

- Change default SECRET_KEY in production
- Use environment variables for sensitive data
- Enable CSRF protection for production
- Configure allowed hosts properly
- Use HTTPS in production
- Implement API rate limiting

## 📈 Scaling Considerations

- Use PostgreSQL or MongoDB for production
- Implement caching with Redis
- Add API rate limiting
- Use background tasks for data processing
- Implement data archiving for old readings
- Add monitoring and logging

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   python manage.py runserver 8080
   ```

2. **Database migration errors**
   ```bash
   python manage.py migrate --fake-initial
   ```

3. **Static files not loading**
   ```bash
   python manage.py collectstatic
   ```

4. **CORS errors**
   - Check CORS_ALLOWED_ORIGINS in settings.py

## 📞 Support

For issues and questions:
- Check Django documentation
- Review API endpoint responses
- Check browser console for JavaScript errors
- Verify database connections

---

**Built with ❤️ using Django, Chart.js, and Bootstrap**
