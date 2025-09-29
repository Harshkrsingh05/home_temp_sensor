#!/usr/bin/env python3
"""
IoT Device Simulator for Smart Home Temperature Logger

This script simulates an ESP8266/ESP32 with DHT11/DHT22 sensor
sending temperature and humidity data to the Django REST API.
"""

import requests
import random
import time
import json
from datetime import datetime
import argparse


class IoTDeviceSimulator:
    def __init__(self, base_url="http://localhost:8000", device_id="ESP32_001"):
        self.base_url = base_url.rstrip('/')
        self.device_id = device_id
        self.api_endpoint = f"{self.base_url}/api/temperature/"
        self.location = "Living Room"
        
    def generate_sensor_data(self):
        """
        Generate realistic temperature and humidity data
        """
        # Base temperature with some variation (simulating room temperature)
        base_temp = 22.0  # 22°C base temperature
        temp_variation = random.uniform(-3, 3)  # ±3°C variation
        temperature = round(base_temp + temp_variation, 1)
        
        # Humidity typically ranges from 30-70% in homes
        base_humidity = 45.0
        humidity_variation = random.uniform(-15, 15)
        humidity = round(max(20, min(80, base_humidity + humidity_variation)), 1)
        
        return {
            "device_id": self.device_id,
            "temperature": temperature,
            "humidity": humidity,
            "location": self.location
        }
    
    def send_data(self, data):
        """
        Send sensor data to the Django REST API
        """
        try:
            headers = {
                'Content-Type': 'application/json',
                'User-Agent': 'IoT-Device-Simulator/1.0'
            }
            
            response = requests.post(
                self.api_endpoint,
                json=data,
                headers=headers,
                timeout=10
            )
            
            if response.status_code == 201:
                print(f"✅ Data sent successfully: {data['temperature']}°C, {data['humidity']}%")
                return True
            else:
                print(f"❌ Failed to send data. Status: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            print("❌ Connection error. Is the Django server running?")
            return False
        except requests.exceptions.Timeout:
            print("❌ Request timeout")
            return False
        except Exception as e:
            print(f"❌ Error sending data: {e}")
            return False
    
    def run_continuous(self, interval=30):
        """
        Run the simulator continuously, sending data at specified intervals
        """
        print(f"🚀 Starting IoT Device Simulator")
        print(f"📡 Device ID: {self.device_id}")
        print(f"🌡️  Location: {self.location}")
        print(f"⏱️  Interval: {interval} seconds")
        print(f"🎯 API Endpoint: {self.api_endpoint}")
        print(f"{'='*50}")
        
        try:
            while True:
                data = self.generate_sensor_data()
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] Sending data...")
                
                success = self.send_data(data)
                if not success:
                    print("Retrying in 5 seconds...")
                    time.sleep(5)
                    continue
                
                time.sleep(interval)
                
        except KeyboardInterrupt:
            print("\n🛑 Simulator stopped by user")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
    
    def send_single_reading(self):
        """
        Send a single reading and exit
        """
        data = self.generate_sensor_data()
        print(f"📤 Sending single reading: {data}")
        
        success = self.send_data(data)
        return success
    
    def send_test_data(self, count=10):
        """
        Send multiple test readings
        """
        print(f"🧪 Sending {count} test readings...")
        
        successful = 0
        for i in range(count):
            data = self.generate_sensor_data()
            print(f"[{i+1}/{count}] ", end="")
            
            if self.send_data(data):
                successful += 1
            
            time.sleep(1)  # Short delay between readings
        
        print(f"\n✅ Successfully sent {successful}/{count} readings")


def main():
    parser = argparse.ArgumentParser(description="IoT Device Simulator for Smart Home Temperature Logger")
    
    parser.add_argument("--url", default="http://localhost:8000", 
                       help="Base URL of the Django server (default: http://localhost:8000)")
    parser.add_argument("--device-id", default="ESP32_001",
                       help="Device ID for the simulated IoT device (default: ESP32_001)")
    parser.add_argument("--location", default="Living Room",
                       help="Location of the sensor (default: Living Room)")
    parser.add_argument("--interval", type=int, default=30,
                       help="Interval between readings in seconds (default: 30)")
    
    # Action modes
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--continuous", action="store_true",
                      help="Run continuously sending data at specified intervals")
    group.add_argument("--single", action="store_true",
                      help="Send a single reading and exit")
    group.add_argument("--test", type=int, metavar="COUNT",
                      help="Send COUNT test readings")
    
    args = parser.parse_args()
    
    # Create simulator instance
    simulator = IoTDeviceSimulator(args.url, args.device_id)
    simulator.location = args.location
    
    # Run based on mode
    if args.continuous:
        simulator.run_continuous(args.interval)
    elif args.single:
        success = simulator.send_single_reading()
        exit(0 if success else 1)
    elif args.test:
        simulator.send_test_data(args.test)


if __name__ == "__main__":
    main()
