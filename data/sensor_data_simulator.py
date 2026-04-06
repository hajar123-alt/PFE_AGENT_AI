import random
import time
import requests
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Any
import threading
import json

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from config.settings import settings

class SensorDataSimulator:
    """Simulates realistic sensor data for ocp equipment"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.running = False
        self.equipment_configs = self._setup_equipment_configs()
        
    def _setup_equipment_configs(self) -> List[Dict[str, Any]]:
        """Setup equipment configurations with baseline values"""
        return [
            {
                "equipment_id": "10-AG-002",
                "equipment_type": "AGITATEUR_HEAD-STATION",
                "location": "Head station",
                "sensors": {
                    "vibration": {"baseline": 1.2, "variance": 0.3, "unit": "g", "anomaly_prob": 0.05},
                    "temperature": {"baseline": 65.0, "variance": 8.0, "unit": "°C", "anomaly_prob": 0.03},
                    "pressure": {"baseline": 35.0, "variance": 5.0, "unit": "KPA", "anomaly_prob": 0.04},
                    "niveau-de-huil": {"baseline": 10 , "variance": 1, "unit": "%", "anomaly_prob": 0.02}
                }
            },
            {
                "equipment_id": "10-PU-002",
                "equipment_type": "POMPE_TRAIN_A_HEAD-STATION",
                "location": "Head station",
                "sensors": {
                    "vibration": {"baseline": 4.5, "variance": 0.1, "unit": "g", "anomaly_prob": 0.04},
                    "temperature": {"baseline": 55.0, "variance": 6.0, "unit": "°C", "anomaly_prob": 0.03},
                    "flow_rate": {"baseline": 4500, "variance": 100, "unit": "m³/h", "anomaly_prob": 0.06},
                    "pressure": {"baseline": 5100, "variance": 100, "unit": "KPA", "anomaly_prob": 0.03}
                }
            },
            {
                "equipment_id": "10-TK-001",
                "equipment_type": "TANK_HEAD-STATION",
                "location": "Head station",
                "sensors": {
                    "tank_level": {"baseline": 70 , "variance": 20 , "unit": "%", "anomaly_prob": 0.07},
                    "Densite": {"baseline": 85.0, "variance": 12.0, "unit": "kg/m³", "anomaly_prob": 0.03},
                  
                }
            },
            {
                "equipment_id": "10-PU-012",
                "equipment_type": "POMPE_TRAIN_B_HEAD-STATION",
                "location": "Head station",
                "sensors": {
                    "temperature": {"baseline": 45.0, "variance": 5.0, "unit": "°C", "anomaly_prob": 0.03},
                    "pressure": {"baseline": 5100 , "variance": 100 , "unit": "KPA", "anomaly_prob": 0.02},
                    "flow_rate": {"baseline": 4500 , "variance": 100 , "unit": "m³/h", "anomaly_prob": 0.04},
                     "vibration": {"baseline": 4.5, "variance": 0.1, "unit": "g", "anomaly_prob": 0.04}
                }
            },
            {
                "equipment_id": "10-PIPE-16",
                "equipment_type": "Pipeline_HEAD-STATION_TO_TERMINAL",
                "location": "Head station",
                "sensors": {
                    "pressure": {"baseline":4100, "variance": 700, "unit": "KPA", "anomaly_prob": 0.05},
                    "flow_rate": {"baseline": 4200, "variance": 700, "unit": "m³/h", "anomaly_prob": 0.06},
                    "tank_level": {"baseline":60, "variance": 20, "unit": "%", "anomaly_prob": 0.03},
                     "Densite": {"baseline": 1000, "variance": 10, "unit": "kg/m³", "anomaly_prob": 0.03},
                   
                }
            }
        ]
    
    def generate_sensor_reading(self, equipment_config: Dict, sensor_type: str, 
                              sensor_config: Dict) -> float:
        """Generate a single sensor reading"""
        baseline = sensor_config["baseline"]
        variance = sensor_config["variance"]
        anomaly_prob = sensor_config["anomaly_prob"]
        
        # Decide if this should be an anomalous reading
        if random.random() < anomaly_prob:
            # Generate anomalous reading
            anomaly_factor = random.choice([2.0, 2.5, 3.0, 0.3, 0.2])  # High or low anomaly
            value = baseline * anomaly_factor + random.gauss(0, variance * 0.5)
        else:
            # Generate normal reading
            value = baseline + random.gauss(0, variance)
        
        # Add some time-based patterns (e.g., daily cycles for temperature)
        if sensor_type == "temperature":
            hour = datetime.now().hour
            daily_variation = 5 * np.sin(2 * np.pi * hour / 24)  # Daily temperature cycle
            value += daily_variation
        
        # Ensure minimum values make sense
        if sensor_type in ["pressure", "flow_rate", "tank_level", "niveau-de-huil"]:
            value = max(0, value)
        
        if sensor_type == "tank_level":
            value = min(100, max(0, value))  # Tank level should be 0-100%
        
        return round(value, 2)
    
    def send_sensor_data(self, equipment_id: str, equipment_type: str, 
                        sensor_type: str, value: float, unit: str, location: str):
        """Send sensor data to the API"""
        try:
            payload = {
                "equipment_id": equipment_id,
                "equipment_type": equipment_type,
                "sensor_type": sensor_type,
                "value": value,
                "unit": unit,
                "location": location
            }
            
            response = requests.post(
                f"{self.base_url}/sensor-data",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                print(f"✅ Sent: {equipment_id} {sensor_type}: {value} {unit}")
            else:
                print(f"❌ Failed to send data: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Network error: {str(e)}")
        except Exception as e:
            print(f"❌ Error sending sensor data: {str(e)}")
    
    def simulate_equipment_data(self, equipment_config: Dict):
        """Simulate data for a single piece of equipment"""
        equipment_id = equipment_config["equipment_id"]
        equipment_type = equipment_config["equipment_type"]
        location = equipment_config["location"]
        
        while self.running:
            try:
                # Generate data for each sensor
                for sensor_type, sensor_config in equipment_config["sensors"].items():
                    value = self.generate_sensor_reading(equipment_config, sensor_type, sensor_config)
                    unit = sensor_config["unit"]
                    
                    self.send_sensor_data(equipment_id, equipment_type, sensor_type, value, unit, location)
                    
                    # Small delay between sensors
                    time.sleep(1.0)  # Increased delay to reduce load
                
                # Wait before next cycle
                time.sleep(settings.SIMULATION_INTERVAL * 2)  # Double the interval to reduce load
                
            except Exception as e:
                print(f"❌ Error simulating data for {equipment_id}: {str(e)}")
                time.sleep(5)  # Wait before retrying
    
    def start_simulation(self):
        """Start simulating data for all equipment"""
        print(f"🚀 Starting sensor data simulation for {len(self.equipment_configs)} equipment units...")
        self.running = True
        
        # Start a thread for each equipment
        threads = []
        for equipment_config in self.equipment_configs:
            thread = threading.Thread(
                target=self.simulate_equipment_data,
                args=(equipment_config,),
                daemon=True
            )
            threads.append(thread)
            thread.start()
            time.sleep(1)  # Stagger the start times
        
        print(f"✅ Simulation started with {len(threads)} equipment threads")
        
        try:
            # Keep main thread alive
            while self.running:
                time.sleep(10)
                print(f"📊 Simulation running... {datetime.now().strftime('%H:%M:%S')}")
        except KeyboardInterrupt:
            print("\n🛑 Stopping simulation...")
            self.stop_simulation()
    
    def stop_simulation(self):
        """Stop the simulation"""
        self.running = False
        print("✅ Simulation stopped")
    
    def generate_batch_data(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Generate historical batch data for the specified number of hours"""
        batch_data = []
        current_time = datetime.now() - timedelta(hours=hours)
        
        while current_time <= datetime.now():
            for equipment_config in self.equipment_configs:
                equipment_id = equipment_config["equipment_id"]
                equipment_type = equipment_config["equipment_type"]
                location = equipment_config["location"]
                
                for sensor_type, sensor_config in equipment_config["sensors"].items():
                    value = self.generate_sensor_reading(equipment_config, sensor_type, sensor_config)
                    unit = sensor_config["unit"]
                    
                    batch_data.append({
                        "equipment_id": equipment_id,
                        "equipment_type": equipment_type,
                        "sensor_type": sensor_type,
                        "value": value,
                        "unit": unit,
                        "location": location,
                        "timestamp": current_time.isoformat()
                    })
            
            current_time += timedelta(minutes=15)  # Generate data every 15 minutes
        
        return batch_data

def main():
    """Main function to run the simulator"""
    simulator = SensorDataSimulator()
    
    print("OCP Sensor Data Simulator")
    print("================================")
    print("1. Start real-time simulation")
    print("2. Generate batch historical data")
    print("3. Exit")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        print("\nStarting real-time simulation...")
        print("Press Ctrl+C to stop")
        simulator.start_simulation()
    
    elif choice == "2":
        hours = int(input("Enter number of hours of historical data to generate (default 24): ") or "24")
        print(f"\nGenerating {hours} hours of historical data...")
        
        batch_data = simulator.generate_batch_data(hours)
        
        # Save to file
        filename = f"historical_data_{hours}h_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(filename, 'w') as f:
            json.dump(batch_data, f, indent=2)
        
        print(f"✅ Generated {len(batch_data)} data points")
        print(f"✅ Saved to {filename}")
    
    elif choice == "3":
        print("Goodbye!")
    
    else:
        print("Invalid choice!")

if __name__ == "__main__":
    main()
