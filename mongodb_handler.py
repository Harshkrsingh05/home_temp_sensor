"""
MongoDB integration for Smart Home Temperature Logger

This module provides direct MongoDB integration using pymongo.
Use this when you want to store data directly in MongoDB instead of using Django ORM.
"""

import pymongo
from datetime import datetime, timedelta
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class MongoDBHandler:
    """
    Direct MongoDB handler for temperature readings
    """
    
    def __init__(self):
        self.client = None
        self.db = None
        self.collection = None
        self.connect()
    
    def connect(self):
        """
        Connect to MongoDB using settings from Django configuration
        """
        try:
            mongodb_settings = getattr(settings, 'MONGODB_SETTINGS', {})
            
            host = mongodb_settings.get('host', 'localhost')
            port = mongodb_settings.get('port', 27017)
            db_name = mongodb_settings.get('db', 'smarthome_db')
            
            # Create MongoDB connection
            self.client = pymongo.MongoClient(host, port)
            self.db = self.client[db_name]
            self.collection = self.db.temperature_readings
            
            # Create indexes for better performance
            self.collection.create_index([("device_id", 1)])
            self.collection.create_index([("timestamp", -1)])
            self.collection.create_index([("device_id", 1), ("timestamp", -1)])
            
            logger.info(f"Connected to MongoDB: {host}:{port}/{db_name}")
            
        except Exception as e:
            logger.error(f"Failed to connect to MongoDB: {e}")
            raise
    
    def insert_reading(self, device_id, temperature, humidity=None, location="Unknown"):
        """
        Insert a temperature reading into MongoDB
        
        Args:
            device_id (str): Unique device identifier
            temperature (float): Temperature in Celsius
            humidity (float, optional): Humidity percentage
            location (str): Physical location of the sensor
        
        Returns:
            str: Inserted document ID
        """
        try:
            document = {
                'device_id': device_id,
                'temperature': float(temperature),
                'humidity': float(humidity) if humidity is not None else None,
                'location': location,
                'timestamp': datetime.utcnow()
            }
            
            result = self.collection.insert_one(document)
            logger.info(f"Inserted reading: {device_id} - {temperature}°C")
            return str(result.inserted_id)
            
        except Exception as e:
            logger.error(f"Failed to insert reading: {e}")
            raise
    
    def get_readings(self, device_id=None, hours=24, limit=100):
        """
        Retrieve temperature readings from MongoDB
        
        Args:
            device_id (str, optional): Filter by device ID
            hours (int): Get readings from last N hours
            limit (int): Maximum number of readings to return
        
        Returns:
            list: List of temperature readings
        """
        try:
            # Build query filter
            query = {}
            
            if device_id:
                query['device_id'] = device_id
            
            # Filter by time range
            if hours:
                time_threshold = datetime.utcnow() - timedelta(hours=hours)
                query['timestamp'] = {'$gte': time_threshold}
            
            # Execute query
            cursor = self.collection.find(query).sort('timestamp', -1).limit(limit)
            
            readings = []
            for doc in cursor:
                doc['_id'] = str(doc['_id'])  # Convert ObjectId to string
                readings.append(doc)
            
            return readings
            
        except Exception as e:
            logger.error(f"Failed to retrieve readings: {e}")
            raise
    
    def get_statistics(self, device_id=None, hours=24):
        """
        Get temperature statistics from MongoDB
        
        Args:
            device_id (str, optional): Filter by device ID
            hours (int): Calculate stats for last N hours
        
        Returns:
            dict: Statistics including avg, min, max temperatures
        """
        try:
            # Build match stage for aggregation
            match_stage = {}
            
            if device_id:
                match_stage['device_id'] = device_id
            
            if hours:
                time_threshold = datetime.utcnow() - timedelta(hours=hours)
                match_stage['timestamp'] = {'$gte': time_threshold}
            
            # Aggregation pipeline
            pipeline = []
            
            if match_stage:
                pipeline.append({'$match': match_stage})
            
            pipeline.extend([
                {
                    '$group': {
                        '_id': None,
                        'avg_temperature': {'$avg': '$temperature'},
                        'min_temperature': {'$min': '$temperature'},
                        'max_temperature': {'$max': '$temperature'},
                        'total_readings': {'$sum': 1},
                        'device_count': {'$addToSet': '$device_id'}
                    }
                },
                {
                    '$project': {
                        '_id': 0,
                        'avg_temperature': {'$round': ['$avg_temperature', 1]},
                        'min_temperature': 1,
                        'max_temperature': 1,
                        'total_readings': 1,
                        'device_count': {'$size': '$device_count'}
                    }
                }
            ])
            
            result = list(self.collection.aggregate(pipeline))
            
            if result:
                return result[0]
            else:
                return {
                    'avg_temperature': 0,
                    'min_temperature': 0,
                    'max_temperature': 0,
                    'total_readings': 0,
                    'device_count': 0
                }
                
        except Exception as e:
            logger.error(f"Failed to get statistics: {e}")
            raise
    
    def get_chart_data(self, device_id=None, hours=24, limit=100):
        """
        Get data formatted for Chart.js
        
        Args:
            device_id (str, optional): Filter by device ID
            hours (int): Get data from last N hours
            limit (int): Maximum number of data points
        
        Returns:
            dict: Chart.js formatted data
        """
        try:
            readings = self.get_readings(device_id, hours, limit)
            
            # Sort by timestamp (oldest first for chart)
            readings.sort(key=lambda x: x['timestamp'])
            
            chart_data = {
                'labels': [reading['timestamp'].strftime('%H:%M') for reading in readings],
                'datasets': [
                    {
                        'label': 'Temperature (°C)',
                        'data': [reading['temperature'] for reading in readings],
                        'borderColor': 'rgb(75, 192, 192)',
                        'backgroundColor': 'rgba(75, 192, 192, 0.2)',
                        'tension': 0.1
                    }
                ]
            }
            
            # Add humidity data if available
            if readings and readings[0].get('humidity') is not None:
                chart_data['datasets'].append({
                    'label': 'Humidity (%)',
                    'data': [reading.get('humidity', 0) for reading in readings],
                    'borderColor': 'rgb(255, 99, 132)',
                    'backgroundColor': 'rgba(255, 99, 132, 0.2)',
                    'tension': 0.1,
                    'yAxisID': 'y1'
                })
            
            return chart_data
            
        except Exception as e:
            logger.error(f"Failed to get chart data: {e}")
            raise
    
    def get_devices(self):
        """
        Get list of all unique device IDs
        
        Returns:
            list: List of device IDs
        """
        try:
            devices = self.collection.distinct('device_id')
            return sorted(devices)
            
        except Exception as e:
            logger.error(f"Failed to get devices: {e}")
            raise
    
    def close_connection(self):
        """
        Close MongoDB connection
        """
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")


# Global MongoDB handler instance
mongodb_handler = MongoDBHandler()


def insert_temperature_reading(device_id, temperature, humidity=None, location="Unknown"):
    """
    Convenience function to insert a temperature reading
    """
    return mongodb_handler.insert_reading(device_id, temperature, humidity, location)


def get_temperature_readings(device_id=None, hours=24, limit=100):
    """
    Convenience function to get temperature readings
    """
    return mongodb_handler.get_readings(device_id, hours, limit)


def get_temperature_statistics(device_id=None, hours=24):
    """
    Convenience function to get temperature statistics
    """
    return mongodb_handler.get_statistics(device_id, hours)


def get_temperature_chart_data(device_id=None, hours=24, limit=100):
    """
    Convenience function to get chart data
    """
    return mongodb_handler.get_chart_data(device_id, hours, limit)
