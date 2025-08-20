#!/usr/bin/env python3
"""
IoT Sensor Data Simulation Script

Generates realistic temperature and humidity data for IoT sensor simulation.
Supports multiple sensors, realistic environmental patterns, and various output formats.
"""

import json
import csv
import time
import random
import math
import argparse
import os
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import List, Dict, Any
import uuid


@dataclass
class SensorReading:
    """Data class for sensor readings"""
    sensor_id: str
    sensor_type: str
    location: str
    timestamp: str
    temperature_c: float
    temperature_f: float
    humidity_percent: float
    battery_level: int
    signal_strength: int
    status: str


class IoTSensorSimulator:
    """IoT Sensor Data Simulator"""
    
    def __init__(self):
        self.sensors = []
        self.base_time = datetime.now()
        
    def add_sensor(self, sensor_id: str, location: str, sensor_type: str = "DHT22"):
        """Add a sensor to the simulation"""
        sensor_config = {
            'id': sensor_id,
            'location': location,
            'type': sensor_type,
            'base_temp': random.uniform(18, 25),  # Base temperature in Celsius
            'base_humidity': random.uniform(40, 60),  # Base humidity percentage
            'temp_variation': random.uniform(2, 8),  # Temperature variation range
            'humidity_variation': random.uniform(10, 20),  # Humidity variation range
            'battery_level': random.randint(85, 100),
            'signal_strength': random.randint(-70, -30),  # dBm
            'last_reading_time': self.base_time
        }
        self.sensors.append(sensor_config)
        print(f"Added sensor {sensor_id} at {location}")
    
    def _simulate_environmental_factors(self, current_time: datetime) -> Dict[str, float]:
        """Simulate realistic environmental factors based on time of day and season"""
        hour = current_time.hour
        day_of_year = current_time.timetuple().tm_yday
        
        # Daily temperature pattern (cooler at night, warmer during day)
        daily_temp_factor = math.sin((hour - 6) * math.pi / 12) * 5
        
        # Seasonal temperature pattern (simple approximation)
        seasonal_temp_factor = math.sin((day_of_year - 80) * 2 * math.pi / 365) * 10
        
        # Humidity often inversely related to temperature
        humidity_factor = -daily_temp_factor * 0.8
        
        return {
            'temp_adjustment': daily_temp_factor + seasonal_temp_factor,
            'humidity_adjustment': humidity_factor
        }
    
    def _generate_sensor_reading(self, sensor: Dict[str, Any], reading_time: datetime) -> SensorReading:
        """Generate a single sensor reading"""
        # Get environmental factors
        env_factors = self._simulate_environmental_factors(reading_time)
        
        # Calculate temperature with environmental factors and some random noise
        base_temp = sensor['base_temp']
        temp_variation = sensor['temp_variation']
        temperature_c = (base_temp + 
                        env_factors['temp_adjustment'] + 
                        random.gauss(0, temp_variation/3))
        
        # Ensure reasonable temperature bounds
        temperature_c = max(-20, min(50, temperature_c))
        temperature_f = temperature_c * 9/5 + 32
        
        # Calculate humidity with environmental factors and noise
        base_humidity = sensor['base_humidity']
        humidity_variation = sensor['humidity_variation']
        humidity = (base_humidity + 
                   env_factors['humidity_adjustment'] + 
                   random.gauss(0, humidity_variation/3))
        
        # Ensure humidity bounds
        humidity = max(0, min(100, humidity))
        
        # Simulate battery drain and signal strength variations
        if random.random() < 0.1:  # 10% chance of battery level change
            sensor['battery_level'] = max(0, sensor['battery_level'] - random.randint(0, 2))
        
        if random.random() < 0.2:  # 20% chance of signal strength change
            sensor['signal_strength'] += random.randint(-5, 5)
            sensor['signal_strength'] = max(-100, min(-20, sensor['signal_strength']))
        
        # Determine sensor status
        status = "normal"
        if sensor['battery_level'] < 20:
            status = "low_battery"
        elif sensor['signal_strength'] < -80:
            status = "weak_signal"
        elif temperature_c < -10 or temperature_c > 40:
            status = "extreme_temp"
        elif humidity > 90:
            status = "high_humidity"
        
        return SensorReading(
            sensor_id=sensor['id'],
            sensor_type=sensor['type'],
            location=sensor['location'],
            timestamp=reading_time.isoformat(),
            temperature_c=round(temperature_c, 2),
            temperature_f=round(temperature_f, 2),
            humidity_percent=round(humidity, 2),
            battery_level=sensor['battery_level'],
            signal_strength=sensor['signal_strength'],
            status=status
        )
    
    def generate_readings(self, duration_minutes: int = 60, interval_seconds: int = 30) -> List[SensorReading]:
        """Generate sensor readings for all sensors over a specified duration"""
        readings = []
        current_time = self.base_time
        end_time = self.base_time + timedelta(minutes=duration_minutes)
        
        print(f"Generating readings from {current_time} to {end_time}")
        print(f"Interval: {interval_seconds} seconds")
        
        while current_time <= end_time:
            for sensor in self.sensors:
                reading = self._generate_sensor_reading(sensor, current_time)
                readings.append(reading)
            
            current_time += timedelta(seconds=interval_seconds)
        
        print(f"Generated {len(readings)} total readings from {len(self.sensors)} sensors")
        return readings
    
    def save_to_json(self, readings: List[SensorReading], filename: str):
        """Save readings to JSON file"""
        data = [asdict(reading) for reading in readings]
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
        print(f"Saved {len(readings)} readings to {filename}")
    
    def save_to_csv(self, readings: List[SensorReading], filename: str):
        """Save readings to CSV file"""
        if not readings:
            return
        
        fieldnames = list(asdict(readings[0]).keys())
        with open(filename, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for reading in readings:
                writer.writerow(asdict(reading))
        print(f"Saved {len(readings)} readings to {filename}")
    
    def print_summary(self, readings: List[SensorReading]):
        """Print summary statistics of the generated data"""
        if not readings:
            print("No readings to summarize")
            return
        
        print("\n=== SIMULATION SUMMARY ===")
        print(f"Total readings: {len(readings)}")
        print(f"Sensors: {len(set(r.sensor_id for r in readings))}")
        print(f"Locations: {', '.join(set(r.location for r in readings))}")
        
        temps = [r.temperature_c for r in readings]
        humidities = [r.humidity_percent for r in readings]
        
        print(f"\nTemperature (°C):")
        print(f"  Min: {min(temps):.1f}")
        print(f"  Max: {max(temps):.1f}")
        print(f"  Avg: {sum(temps)/len(temps):.1f}")
        
        print(f"\nHumidity (%):")
        print(f"  Min: {min(humidities):.1f}")
        print(f"  Max: {max(humidities):.1f}")
        print(f"  Avg: {sum(humidities)/len(humidities):.1f}")
        
        # Status distribution
        status_counts = {}
        for reading in readings:
            status_counts[reading.status] = status_counts.get(reading.status, 0) + 1
        
        print(f"\nStatus Distribution:")
        for status, count in status_counts.items():
            print(f"  {status}: {count} ({count/len(readings)*100:.1f}%)")


def main():
    """Main function with command line interface"""
    parser = argparse.ArgumentParser(description='IoT Sensor Data Simulator')
    parser.add_argument('--duration', type=int, default=60, 
                       help='Simulation duration in minutes (default: 60)')
    parser.add_argument('--interval', type=int, default=30,
                       help='Reading interval in seconds (default: 30)')
    parser.add_argument('--sensors', type=int, default=3,
                       help='Number of sensors to simulate (default: 3)')
    parser.add_argument('--output-dir', type=str, default='output',
                       help='Output directory for data files (default: output)')
    parser.add_argument('--format', choices=['json', 'csv', 'both'], default='both',
                       help='Output format (default: both)')
    parser.add_argument('--live', action='store_true',
                       help='Generate live data (print to console)')
    
    args = parser.parse_args()
    
    # Create output directory
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Initialize simulator
    simulator = IoTSensorSimulator()
    
    # Add default sensors
    locations = [
        "Living Room", "Kitchen", "Bedroom", "Office", "Basement", 
        "Garage", "Greenhouse", "Server Room", "Warehouse", "Factory Floor"
    ]
    
    for i in range(args.sensors):
        sensor_id = f"SENSOR_{i+1:03d}"
        location = locations[i % len(locations)]
        simulator.add_sensor(sensor_id, location)
    
    if args.live:
        # Live data generation mode
        print("Starting live data generation. Press Ctrl+C to stop.")
        try:
            while True:
                current_time = datetime.now()
                for sensor in simulator.sensors:
                    reading = simulator._generate_sensor_reading(sensor, current_time)
                    print(f"{reading.timestamp} | {reading.sensor_id} | "
                          f"{reading.location} | {reading.temperature_c}°C | "
                          f"{reading.humidity_percent}% | {reading.status}")
                
                time.sleep(args.interval)
        except KeyboardInterrupt:
            print("\nLive simulation stopped.")
    else:
        # Batch data generation mode
        readings = simulator.generate_readings(args.duration, args.interval)
        
        # Generate timestamp for output files
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save data based on format preference
        if args.format in ['json', 'both']:
            json_file = os.path.join(args.output_dir, f"sensor_data_{timestamp}.json")
            simulator.save_to_json(readings, json_file)
        
        if args.format in ['csv', 'both']:
            csv_file = os.path.join(args.output_dir, f"sensor_data_{timestamp}.csv")
            simulator.save_to_csv(readings, csv_file)
        
        # Print summary
        simulator.print_summary(readings)


if __name__ == "__main__":
    main()