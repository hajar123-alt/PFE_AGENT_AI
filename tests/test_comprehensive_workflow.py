#!/usr/bin/env python3
"""
Comprehensive Test Script for OCP Predictive Maintenance System
Tests all functionality including anomaly detection, alerts, approvals, and tickets
"""

import requests
import json
import time
from datetime import datetime

# API Configuration
BASE_URL = "http://localhost:8000"
API_ENDPOINTS = {
    "health": "/health",
    "sensor_data": "/sensor-data",
    "alerts": "/alerts",
    "tickets": "/maintenance-tickets", 
    "approvals": "/approval-requests",
    "ai_learning": "/ai-learning/summary"
}

def test_health():
    """Test API health endpoint"""
    print("🔍 Testing API Health...")
    try:
        response = requests.get(f"{BASE_URL}{API_ENDPOINTS['health']}", timeout=30)
        if response.status_code == 200:
            print("✅ API is healthy")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
    except requests.exceptions.Timeout:
        print("❌ API health check timeout - server may be overloaded")
        return False
    except Exception as e:
        print(f"❌ API health check error: {e}")
        return False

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
        response = requests.post(f"{BASE_URL}{API_ENDPOINTS['sensor_data']}", json=sensor_data, timeout=30)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Sensor data sent successfully")
            print(f"   Result: {result}")
            return result
        else:
            print(f"❌ Failed to send sensor data: {response.status_code}")
            return None
    except requests.exceptions.Timeout:
        print("❌ Sensor data request timeout - server may be overloaded")
        return None
    except Exception as e:
        print(f"❌ Error sending sensor data: {e}")
        return None

def check_alerts():
    """Check for generated alerts"""
    print("🚨 Checking for alerts...")
    try:
        response = requests.get(f"{BASE_URL}{API_ENDPOINTS['alerts']}", timeout=30)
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
    except requests.exceptions.Timeout:
        print("❌ Alerts request timeout - server may be overloaded")
        return None
    except Exception as e:
        print(f"❌ Error checking alerts: {e}")
        return None

def check_maintenance_tickets():
    """Check for generated maintenance tickets"""
    print("🎫 Checking for maintenance tickets...")
    try:
        response = requests.get(f"{BASE_URL}{API_ENDPOINTS['tickets']}", timeout=30)
        if response.status_code == 200:
            tickets = response.json()
            ticket_count = len(tickets.get("maintenance_tickets", []))
            print(f"✅ Found {ticket_count} maintenance tickets")
            if ticket_count > 0:
                for ticket in tickets["maintenance_tickets"][:3]:  # Show first 3
                    print(f"   - {ticket['equipment_id']}: {ticket['priority']} - {ticket['title'][:50]}...")
            return tickets
        else:
            print(f"❌ Failed to get tickets: {response.status_code}")
            return None
    except requests.exceptions.Timeout:
        print("❌ Tickets request timeout - server may be overloaded")
        return None
    except Exception as e:
        print(f"❌ Error checking tickets: {e}")
        return None

def check_approval_requests():
    """Check for generated approval requests"""
    print("🔐 Checking for approval requests...")
    try:
        response = requests.get(f"{BASE_URL}{API_ENDPOINTS['approvals']}", timeout=30)
        if response.status_code == 200:
            approvals = response.json()
            approval_count = len(approvals.get("approval_requests", []))
            print(f"✅ Found {approval_count} approval requests")
            if approval_count > 0:
                for approval in approvals["approval_requests"][:3]:  # Show first 3
                    print(f"   - {approval['equipment_id']}: {approval['urgency_level']} - {approval['title'][:50]}...")
            return approvals
        else:
            print(f"❌ Failed to get approvals: {response.status_code}")
            return None
    except requests.exceptions.Timeout:
        print("❌ Approvals request timeout - server may be overloaded")
        return None
    except Exception as e:
        print(f"❌ Error checking approvals: {e}")
        return None

def check_ai_learning():
    """Check AI learning metrics"""
    print("🧠 Checking AI learning metrics...")
    try:
        response = requests.get(f"{BASE_URL}{API_ENDPOINTS['ai_learning']}", timeout=30)
        if response.status_code == 200:
            learning = response.json()
            print(f"✅ AI Learning Summary:")
            print(f"   - Total Actions: {learning.get('total_actions', 0)}")
            print(f"   - Success Rate: {learning.get('success_rate', 0):.1f}%")
            print(f"   - Average Confidence: {learning.get('average_confidence', 0):.1f}%")
            return learning
        else:
            print(f"❌ Failed to get AI learning: {response.status_code}")
            return None
    except requests.exceptions.Timeout:
        print("❌ AI Learning request timeout - server may be overloaded")
        return None
    except Exception as e:
        print(f"❌ Error checking AI learning: {e}")
        return None

def run_comprehensive_test():
    """Run comprehensive end-to-end test"""
    print("🧪 Starting Comprehensive End-to-End Test")
    print("=" * 60)
    
    # Give the server a moment to be fully ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    # Step 1: Test API Health
    if not test_health():
        print("❌ API health check failed. Exiting.")
        return
    
    print("\n" + "=" * 60)
    print("📊 TEST 1: Normal Operation (No Anomaly)")
    print("=" * 60)
    
    # Test normal operation
    result1 = send_sensor_data("10-AG-002", "VIBRATION", 0.5)
    time.sleep(5)  # Wait longer for background processing
    check_alerts()
    check_maintenance_tickets()
    check_approval_requests()
    
    print("\n" + "=" * 60)
    print("📊 TEST 2: High Severity Anomaly (Should trigger approval)")
    print("=" * 60)
    
    # Test high severity anomaly (should trigger approval)
    result2 = send_sensor_data("10-AG-002", "VIBRATION",1.2)
    time.sleep(5)  # Wait longer for background processing
    check_alerts()
    check_maintenance_tickets()
    check_approval_requests()
    
    print("\n" + "=" * 60)
    print("📊 TEST 3: Critical Severity Anomaly (Should trigger approval)")
    print("=" * 60)
    
    # Test critical severity anomaly
    result3 = send_sensor_data("10-AG-002", "TEMPERATURE", 100)
    time.sleep(5)  # Wait longer for background processing
    check_alerts()
    check_maintenance_tickets()
    check_approval_requests()
    
    print("\n" + "=" * 60)
    print("📊 TEST 4: Different Equipment Type")
    print("=" * 60)
    
    # Test different equipment
    result4 = send_sensor_data("10-AG-002", "PRESSURE", 100)
    time.sleep(5)  # Wait longer for background processing
    check_alerts()
    check_maintenance_tickets()
    check_approval_requests()
    
    print("\n" + "=" * 60)
    print("📊 FINAL STATUS CHECK")
    print("=" * 60)
    
    # Final status check
    check_alerts()
    check_maintenance_tickets()
    check_approval_requests()
    check_ai_learning()
    
    print("\n" + "=" * 60)
    print("🎉 Comprehensive Test Completed!")
    print("=" * 60)

if __name__ == "__main__":
    run_comprehensive_test() 