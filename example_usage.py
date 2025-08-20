#!/usr/bin/env python3
"""
Example usage of the IoT Sensor Data Simulator

This script demonstrates different ways to use the IoT sensor simulator
for various use cases.
"""

import os
import json
from datetime import datetime
from iot_sensor_simulator import IoTSensorSimulator


def example_basic_simulation():
    """Basic simulation example"""
    print("=== Basic Simulation Example ===")
    
    # Create simulator
    simulator = IoTSensorSimulator()
    
    # Add some sensors
    simulator.add_sensor("TEMP_001", "Living Room", "DHT22")
    simulator.add_sensor("TEMP_002", "Kitchen", "DS18B20")
    simulator.add_sensor("TEMP_003", "Greenhouse", "SHT30")
    
    # Generate 30 minutes of data with 1-minute intervals
    readings = simulator.generate_readings(duration_minutes=30, interval_seconds=60)
    
    # Save to files
    os.makedirs("examples", exist_ok=True)
    simulator.save_to_json(readings, "examples/basic_example.json")
    simulator.save_to_csv(readings, "examples/basic_example.csv")
    
    # Print summary
    simulator.print_summary(readings)
    print()


def example_custom_sensors():
    """Example with custom sensor configuration"""
    print("=== Custom Sensors Example ===")
    
    simulator = IoTSensorSimulator()
    
    # Add sensors for different environments
    environments = [
        ("SERVER_01", "Data Center Rack 1"),
        ("SERVER_02", "Data Center Rack 2"),
        ("HVAC_01", "Main HVAC Unit"),
        ("OUTDOOR_01", "Weather Station"),
        ("COLD_01", "Cold Storage"),
        ("HOT_01", "Furnace Room")
    ]
    
    for sensor_id, location in environments:
        simulator.add_sensor(sensor_id, location)
    
    # Generate 2 hours of data
    readings = simulator.generate_readings(duration_minutes=120, interval_seconds=120)
    
    # Save with timestamp
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    simulator.save_to_json(readings, f"examples/custom_sensors_{timestamp}.json")
    
    # Analyze by location
    print("\nData by Location:")
    location_data = {}
    for reading in readings:
        if reading.location not in location_data:
            location_data[reading.location] = {
                'temps': [],
                'humidity': [],
                'count': 0
            }
        location_data[reading.location]['temps'].append(reading.temperature_c)
        location_data[reading.location]['humidity'].append(reading.humidity_percent)
        location_data[reading.location]['count'] += 1
    
    for location, data in location_data.items():
        avg_temp = sum(data['temps']) / len(data['temps'])
        avg_humidity = sum(data['humidity']) / len(data['humidity'])
        print(f"  {location}: {avg_temp:.1f}°C, {avg_humidity:.1f}%, {data['count']} readings")
    
    print()


def example_live_monitoring():
    """Example of live monitoring simulation"""
    print("=== Live Monitoring Example ===")
    
    simulator = IoTSensorSimulator()
    simulator.add_sensor("MONITOR_01", "Critical System")
    
    print("Generating 10 live readings (simulated)...")
    
    # Simulate live monitoring for 10 readings
    import time
    current_time = datetime.now()
    
    for i in range(10):
        for sensor in simulator.sensors:
            reading = simulator._generate_sensor_reading(sensor, current_time)
            print(f"[{reading.timestamp}] {reading.sensor_id}: "
                  f"{reading.temperature_c}°C, {reading.humidity_percent}% "
                  f"(Status: {reading.status})")
        
        current_time = datetime.now()
        time.sleep(1)  # Wait 1 second between readings
    
    print()


def example_alert_system():
    """Example showing how to implement an alert system"""
    print("=== Alert System Example ===")
    
    simulator = IoTSensorSimulator()
    simulator.add_sensor("ALERT_01", "Critical Equipment Room")
    
    # Generate some data
    readings = simulator.generate_readings(duration_minutes=60, interval_seconds=30)
    
    # Define alert thresholds
    TEMP_HIGH = 30.0
    TEMP_LOW = 15.0
    HUMIDITY_HIGH = 80.0
    HUMIDITY_LOW = 20.0
    
    alerts = []
    
    for reading in readings:
        alert_conditions = []
        
        if reading.temperature_c > TEMP_HIGH:
            alert_conditions.append(f"High temperature: {reading.temperature_c}°C")
        elif reading.temperature_c < TEMP_LOW:
            alert_conditions.append(f"Low temperature: {reading.temperature_c}°C")
        
        if reading.humidity_percent > HUMIDITY_HIGH:
            alert_conditions.append(f"High humidity: {reading.humidity_percent}%")
        elif reading.humidity_percent < HUMIDITY_LOW:
            alert_conditions.append(f"Low humidity: {reading.humidity_percent}%")
        
        if reading.battery_level < 20:
            alert_conditions.append(f"Low battery: {reading.battery_level}%")
        
        if reading.signal_strength < -80:
            alert_conditions.append(f"Weak signal: {reading.signal_strength} dBm")
        
        if alert_conditions:
            alert = {
                'timestamp': reading.timestamp,
                'sensor_id': reading.sensor_id,
                'location': reading.location,
                'conditions': alert_conditions,
                'severity': 'HIGH' if len(alert_conditions) > 1 else 'MEDIUM'
            }
            alerts.append(alert)
    
    print(f"Generated {len(alerts)} alerts from {len(readings)} readings:")
    for alert in alerts[:5]:  # Show first 5 alerts
        print(f"  [{alert['timestamp']}] {alert['sensor_id']} - {alert['severity']}")
        for condition in alert['conditions']:
            print(f"    • {condition}")
    
    if len(alerts) > 5:
        print(f"  ... and {len(alerts) - 5} more alerts")
    
    # Save alerts to file
    os.makedirs("examples", exist_ok=True)
    with open("examples/alerts.json", "w") as f:
        json.dump(alerts, f, indent=2)
    
    print(f"Alerts saved to examples/alerts.json")
    print()


def main():
    """Run all examples"""
    print("IoT Sensor Data Simulator - Usage Examples\n")
    
    # Create examples directory
    os.makedirs("examples", exist_ok=True)
    
    # Run examples
    example_basic_simulation()
    example_custom_sensors()
    example_live_monitoring()
    example_alert_system()
    
    print("All examples completed! Check the 'examples' directory for generated files.")


if __name__ == "__main__":
    main()