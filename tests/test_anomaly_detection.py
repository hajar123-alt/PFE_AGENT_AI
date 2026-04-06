#!/usr/bin/env python3
"""
Simple test script to verify anomaly detection is working
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.app.anomaly_detection import anomaly_detector

def test_anomaly_detection():
    """Test anomaly detection with various sensor types"""
    print("🧪 Testing Anomaly Detection")
    print("=" * 50)
    
    # Test 1: Normal vibration
    print("\n📊 Test 1: Normal Vibration")
    result1 = anomaly_detector.detect_anomaly(
        sensor_type="VIBRATION",
        value=0.5,
        equipment_type="AGITATEUR_HEAD-STATION"
    )
    print(f"Result: {result1}")
    
    # Test 2: High vibration (should trigger anomaly)
    print("\n📊 Test 2: High Vibration")
    result2 = anomaly_detector.detect_anomaly(
        sensor_type="VIBRATION",
        value=1,
        equipment_type="AGITATEUR_HEAD-STATION"
    )
    print(f"Result: {result2}")
    
    # Test 3: Critical temperature (should trigger anomaly)
    print("\n📊 Test 3: Critical Temperature")
    result3 = anomaly_detector.detect_anomaly(
        sensor_type="TEMPERATURE",
        value=100,
        equipment_type="AGITATEUR_HEAD-STATION"
    )
    print(f"Result: {result3}")
    
    # Test 4: High pressure (should trigger anomaly)
    print("\n📊 Test 4: High Pressure")
    result4 = anomaly_detector.detect_anomaly(
        sensor_type="PRESSURE",
        value=100,
        equipment_type="AGITATEUR_HEAD-STATION"
    )
    print(f"Result: {result4}")
    
    print("\n✅ Anomaly detection test completed!")

if __name__ == "__main__":
    test_anomaly_detection() 