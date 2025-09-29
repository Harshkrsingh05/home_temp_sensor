#!/usr/bin/env python3
"""
Add sample data for demonstration
"""

import requests
import random
import time
from datetime import datetime, timedelta

# API endpoint
API_URL = "http://localhost:8000/api/temperature/"

# Sample devices and locations
DEVICES = [
    {"device_id": "ESP32_001", "location": "Living Room"},
    {"device_id": "ESP32_002", "location": "Bedroom"},
    {"device_id": "ESP32_003", "location": "Kitchen"},
    {"device_id": "ESP8266_001", "location": "Garage"},
    {"device_id": "ESP8266_002", "location": "Basement"},
]

def generate_realistic_data(device_info, base_time=None):
    """Generate realistic temperature data for different rooms"""
    if base_time is None:
        base_time = datetime.now()
    
    # Different base temperatures for different rooms
    room_temps = {
        "Living Room": 22.0,
        "Bedroom": 20.5,
        "Kitchen": 24.0,
        "Garage": 15.0,
        "Basement": 18.0,
    }
    
    base_temp = room_temps.get(device_info["location"], 22.0)
    temperature = round(base_temp + random.uniform(-2, 3), 1)
    
    # Humidity varies by location
    if device_info["location"] == "Basement":
        humidity = round(random.uniform(60, 85), 1)  # Higher humidity
    elif device_info["location"] == "Kitchen":
        humidity = round(random.uniform(40, 70), 1)  # Variable due to cooking
    else:
        humidity = round(random.uniform(35, 60), 1)  # Normal room humidity
    
    return {
        "device_id": device_info["device_id"],
        "temperature": temperature,
        "humidity": humidity,
        "location": device_info["location"]
    }

def send_historical_data():
    """Send historical data for the past 24 hours"""
    print("📊 Adding historical data for the past 24 hours...")
    
    # Generate data points every 30 minutes for the past 24 hours
    current_time = datetime.now()
    
    for hours_back in range(24, 0, -1):
        timestamp = current_time - timedelta(hours=hours_back)
        
        # Send data from 2-3 random devices per time slot
        active_devices = random.sample(DEVICES, random.randint(2, 4))
        
        for device in active_devices:
            data = generate_realistic_data(device, timestamp)
            
            try:
                response = requests.post(API_URL, json=data, timeout=5)
                if response.status_code == 201:
                    print(f"✅ {device['device_id']} ({device['location']}): {data['temperature']}°C")
                else:
                    print(f"❌ Failed to send data for {device['device_id']}")
            except Exception as e:
                print(f"❌ Error: {e}")
            
            # Small delay to avoid overwhelming the server
            time.sleep(0.1)
    
    print("✅ Historical data loading complete!")

def send_current_readings():
    """Send current readings from all devices"""
    print("🌡️  Sending current readings from all devices...")
    
    for device in DEVICES:
        data = generate_realistic_data(device)
        
        try:
            response = requests.post(API_URL, json=data, timeout=5)
            if response.status_code == 201:
                print(f"✅ {device['device_id']} ({device['location']}): {data['temperature']}°C, {data['humidity']}%")
            else:
                print(f"❌ Failed to send data for {device['device_id']}")
        except Exception as e:
            print(f"❌ Error: {e}")
        
        time.sleep(0.5)

if __name__ == "__main__":
    print("🏠 Smart Home Temperature Logger - Sample Data Generator")
    print("="*60)
    
    # Add current readings
    send_current_readings()
    
    print("\n" + "="*60)
    
    # Add historical data
    send_historical_data()
    
    print("\n🎉 Sample data generation complete!")
    print("📱 Visit http://localhost:8000/dashboard/ to view the data")
    print("🔧 API endpoint: http://localhost:8000/api/temperature/")
