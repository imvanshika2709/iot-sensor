# IoT Sensor Data Simulation

A Python script for generating realistic IoT sensor data including temperature and humidity readings. This simulator creates fake sensor data with realistic environmental patterns, battery levels, signal strength, and status information.

## Features

- **Realistic Data Generation**: Simulates temperature and humidity with daily and seasonal patterns
- **Multiple Sensors**: Support for multiple sensors in different locations
- **Environmental Factors**: Accounts for time-of-day and seasonal variations
- **Battery & Signal Simulation**: Includes battery drain and signal strength variations
- **Status Monitoring**: Tracks sensor status (normal, low_battery, weak_signal, etc.)
- **Multiple Output Formats**: JSON and CSV export options
- **Live Data Mode**: Real-time data generation for testing
- **Configurable Parameters**: Customizable duration, intervals, and sensor count

## Quick Start

### Basic Usage

Generate 60 minutes of data from 3 sensors with 30-second intervals:

```bash
python3 iot_sensor_simulator.py
```

### Custom Configuration

```bash
# Generate 2 hours of data from 5 sensors with 1-minute intervals
python3 iot_sensor_simulator.py --duration 120 --interval 60 --sensors 5

# Live data generation (press Ctrl+C to stop)
python3 iot_sensor_simulator.py --live --interval 5

# Export only JSON format
python3 iot_sensor_simulator.py --format json --output-dir data
```

## Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--duration` | Simulation duration in minutes | 60 |
| `--interval` | Reading interval in seconds | 30 |
| `--sensors` | Number of sensors to simulate | 3 |
| `--output-dir` | Output directory for data files | `output` |
| `--format` | Output format: `json`, `csv`, or `both` | `both` |
| `--live` | Generate live data (print to console) | False |

## Output Data Structure

Each sensor reading includes:

```json
{
  "sensor_id": "SENSOR_001",
  "sensor_type": "DHT22",
  "location": "Living Room",
  "timestamp": "2024-01-15T10:30:00.123456",
  "temperature_c": 22.5,
  "temperature_f": 72.5,
  "humidity_percent": 45.2,
  "battery_level": 85,
  "signal_strength": -65,
  "status": "normal"
}
```

### Status Values

- `normal`: All parameters within normal ranges
- `low_battery`: Battery level below 20%
- `weak_signal`: Signal strength below -80 dBm
- `extreme_temp`: Temperature outside -10°C to 40°C range
- `high_humidity`: Humidity above 90%

## Data Patterns

The simulator creates realistic data by incorporating:

1. **Daily Temperature Cycles**: Cooler temperatures at night, warmer during the day
2. **Seasonal Variations**: Temperature changes throughout the year
3. **Humidity Correlation**: Humidity often inversely related to temperature
4. **Random Noise**: Natural sensor variations and environmental fluctuations
5. **Battery Drain**: Gradual battery level decrease over time
6. **Signal Fluctuations**: Realistic wireless signal strength variations

## Example Usage Scenarios

### 1. Testing IoT Applications

```bash
# Generate test data for your IoT dashboard
python3 iot_sensor_simulator.py --duration 1440 --interval 300 --sensors 10
```

### 2. Live Demo Mode

```bash
# Real-time data for demonstrations
python3 iot_sensor_simulator.py --live --interval 5 --sensors 3
```

### 3. Data Analysis Training

```bash
# Large dataset for analysis practice
python3 iot_sensor_simulator.py --duration 10080 --interval 600 --sensors 20 --format csv
```

## Integration Examples

### Reading Generated Data in Python

```python
import json
import pandas as pd

# Load JSON data
with open('output/sensor_data_20240115_103000.json', 'r') as f:
    data = json.load(f)

# Convert to pandas DataFrame for analysis
df = pd.DataFrame(data)
df['timestamp'] = pd.to_datetime(df['timestamp'])

# Basic statistics
print(df['temperature_c'].describe())
print(df.groupby('location')['humidity_percent'].mean())
```

### Using with MQTT (Example)

```python
import json
import paho.mqtt.client as mqtt
from iot_sensor_simulator import IoTSensorSimulator

# Setup MQTT client
client = mqtt.Client()
client.connect("localhost", 1883, 60)

# Generate and publish data
simulator = IoTSensorSimulator()
simulator.add_sensor("SENSOR_001", "Living Room")

readings = simulator.generate_readings(duration_minutes=60, interval_seconds=30)

for reading in readings:
    topic = f"sensors/{reading.sensor_id}/data"
    payload = json.dumps(asdict(reading))
    client.publish(topic, payload)
```

## Output Files

The simulator creates timestamped files in the specified output directory:

- `sensor_data_YYYYMMDD_HHMMSS.json` - JSON format
- `sensor_data_YYYYMMDD_HHMMSS.csv` - CSV format

## Sensor Locations

Default sensor locations include:
- Living Room
- Kitchen
- Bedroom
- Office
- Basement
- Garage
- Greenhouse
- Server Room
- Warehouse
- Factory Floor

## Installation

1. Clone or download this repository
2. (Optional) Install additional dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the simulator:
   ```bash
   python3 iot_sensor_simulator.py
   ```

## License

This project is open source and available under the MIT License.

## Contributing

Feel free to submit issues, feature requests, or pull requests to improve the simulator.

## Future Enhancements

- [ ] GPS coordinates for sensors
- [ ] More sensor types (pressure, light, motion)
- [ ] Network connectivity simulation
- [ ] Data corruption/missing data simulation
- [ ] MQTT publisher integration
- [ ] Web dashboard for live monitoring
- [ ] Database storage options
- [ ] Alert/threshold system