#!/usr/bin/env python3
"""
Debug script to test workflow execution step by step
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.app.agent_service import maintenance_agent
from backend.app.anomaly_detection import anomaly_detector

def test_workflow_step_by_step():
    """Test workflow execution step by step"""
    print("🧪 Testing Workflow Step by Step")
    print("=" * 50)
    
    # Test sensor data
    sensor_data = {
        "equipment_id": "DEBUG_001",
        "equipment_type": "AGITATEUR_HEAD-STATION",
        "sensor_type": "VIBRATION",
        "value": 1.2,
        "unit": "mm/s",
        "location": "Head station"
    }
    
    print(f"📡 Sensor Data: {sensor_data}")
    
    # Test anomaly detection directly
    print("\n🔍 Testing Anomaly Detection...")
    anomaly_result = anomaly_detector.detect_anomaly(
        sensor_type=sensor_data["sensor_type"],
        value=sensor_data["value"],
        equipment_type=sensor_data["equipment_type"]
    )
    print(f"Anomaly Result: {anomaly_result}")
    
    # Test workflow execution
    print("\n🔄 Testing Workflow Execution...")
    try:
        result = maintenance_agent.process_sensor_data(sensor_data)
        print(f"Workflow Result: {result}")
    except Exception as e:
        print(f"❌ Workflow Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_workflow_step_by_step() 