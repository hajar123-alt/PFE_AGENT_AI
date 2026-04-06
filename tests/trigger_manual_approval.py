#!/usr/bin/env python3
"""
Script to trigger manual approval requests in the OCP Predictive Maintenance System
"""

import requests
import json
import time
from datetime import datetime

# API Configuration
BASE_URL = "http://localhost:8000"

def send_sensor_data(equipment_id, sensor_type, value, location="Head station"):
    """Send sensor data to trigger workflow"""
    print(f"📡 Sending sensor data: {equipment_id} - {sensor_type} = {value}")
    
    sensor_data = {
        "equipment_id": equipment_id,
        "equipment_type": "AGITATEUR_HEAD-STATION" if "AG" in equipment_id else "POMPE",
        "sensor_type": sensor_type,
        "value": value,
        "unit": "mm/s" if sensor_type == "VIBRATION" else "°C" if sensor_type == "TEMPERATURE" else "KPA",
        "location": location,
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        response = requests.post(f"{BASE_URL}/sensor-data", json=sensor_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Sensor data sent successfully")
            print(f"   Result: {result}")
            return result
        else:
            print(f"❌ Failed to send sensor data: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error sending sensor data: {e}")
        return None

def check_approval_requests():
    """Check for generated approval requests"""
    print("🔐 Checking for approval requests...")
    try:
        response = requests.get(f"{BASE_URL}/approval-requests")
        if response.status_code == 200:
            approvals = response.json()
            approval_count = len(approvals.get("approval_requests", []))
            print(f"✅ Found {approval_count} approval requests")
            if approval_count > 0:
                for approval in approvals["approval_requests"]:
                    print(f"   - ID: {approval['id']}")
                    print(f"     Equipment: {approval['equipment_id']}")
                    print(f"     Type: {approval['approval_type']}")
                    print(f"     Urgency: {approval['urgency_level']}")
                    print(f"     Status: {approval['status']}")
                    print(f"     Title: {approval['title']}")
                    print(f"     Description: {approval['description'][:100]}...")
                    print(f"     AI Recommendation: {approval['ai_recommendation'][:100]}...")
                    print(f"     Created: {approval['created_at']}")
                    print(f"     Expires: {approval['expires_at']}")
                    print("     " + "-" * 50)
            return approvals
        else:
            print(f"❌ Failed to get approvals: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error checking approvals: {e}")
        return None

def check_alerts():
    """Check for generated alerts"""
    print("🚨 Checking for alerts...")
    try:
        response = requests.get(f"{BASE_URL}/alerts")
        if response.status_code == 200:
            alerts = response.json()
            alert_count = len(alerts.get("alerts", []))
            print(f"✅ Found {alert_count} alerts")
            if alert_count > 0:
                for alert in alerts["alerts"][:3]:  # Show first 3
                    print(f"   - {alert['equipment_id']}: {alert['severity']} - {alert['description'][:50]}...")
            return alerts
        else:
            print(f"❌ Failed to get alerts: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error checking alerts: {e}")
        return None

def main():
    """Main function to trigger manual approval"""
    print("🔐 Manual Approval Trigger Script")
    print("=" * 60)
    
    # Test 1: COMPRESSOR with TEMPERATURE sensor - MEDIUM severity (should trigger approval)
    print("\n📊 TEST 1: COMPRESSOR Temperature - MEDIUM Severity")
    print("This should trigger a PROCEDURE_CHANGE approval request")
    print("-" * 60)
    
    # Temperature threshold is 85°C, warning range is 85-93.5°C (MEDIUM severity)
    result1 = send_sensor_data("10-AG-002", "TEMPERATURE", 90.0)
    time.sleep(3)
    check_alerts()
    check_approval_requests()
    
    # Test 2: COMPRESSOR with VIBRATION sensor - CRITICAL severity (should trigger approval)
    print("\n📊 TEST 2: COMPRESSOR Vibration - CRITICAL Severity")
    print("This should trigger a CRITICAL_MAINTENANCE approval request")
    print("-" * 60)
    
    # Vibration threshold is 2.5g, critical range is >3.75g
    result2 = send_sensor_data("10-AG-002", "VIBRATION", 1.2)
    time.sleep(3)
    check_alerts()
    check_approval_requests()
    
    # Test 3: COMPRESSOR with PRESSURE sensor - CRITICAL severity (should trigger approval)
    print("\n📊 TEST 3: COMPRESSOR Pressure - CRITICAL Severity")
    print("This should trigger a CRITICAL_MAINTENANCE approval request")
    print("-" * 60)
    
    # Pressure threshold is 50 bar, critical range is >60 bar
    result3 = send_sensor_data("10-AG-002", "PRESSURE", 100)
    time.sleep(3)
    check_alerts()
    check_approval_requests()
    
    print("\n" + "=" * 60)
    print("🎯 MANUAL APPROVAL TRIGGER COMPLETE")
    print("=" * 60)
    print("Check the approval requests above to see which ones were created.")
    print("You can now use the frontend or API to approve/reject these requests.")

if __name__ == "__main__":
    main() 