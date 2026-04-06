#!/usr/bin/env python3
"""
Simple script to test all main API endpoints
"""

import requests
import time

BASE_URL = "http://localhost:8000"

def test_endpoint(endpoint, method="GET", data=None, description=""):
    """Test a single endpoint"""
    print(f"🔍 Testing {description} ({method} {endpoint})")
    
    try:
        url = f"{BASE_URL}{endpoint}"
        start_time = time.time()
        
        if method == "GET":
            response = requests.get(url, timeout=30)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=30)
        
        end_time = time.time()
        response_time = end_time - start_time
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Success ({response_time:.2f}s)")
            if isinstance(result, dict):
                if "total_alerts" in result:
                    print(f"   📊 Found {result.get('total_alerts', 0)} alerts")
                elif "total_requests" in result:
                    print(f"   📊 Found {result.get('total_requests', 0)} approval requests")
                elif "total_tickets" in result:
                    print(f"   📊 Found {result.get('total_tickets', 0)} maintenance tickets")
            return True
        else:
            print(f"❌ Failed: HTTP {response.status_code}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ Timeout after 30 seconds")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False

def main():
    """Test all main endpoints"""
    print("🧪 Testing API Endpoints")
    print("=" * 50)
    
    endpoints = [
        ("/health", "GET", None, "Health Check"),
        ("/alerts", "GET", None, "Alerts"),
        ("/approval-requests", "GET", None, "Approval Requests"),
        ("/maintenance-tickets", "GET", None, "Maintenance Tickets"),
        ("/ai-learning/summary", "GET", None, "AI Learning Summary"),
        ("/dashboard/summary", "GET", None, "Dashboard Summary"),
    ]
    
    success_count = 0
    total_count = len(endpoints)
    
    for endpoint, method, data, description in endpoints:
        if test_endpoint(endpoint, method, data, description):
            success_count += 1
        print()
    
    print("=" * 50)
    print(f"📊 Results: {success_count}/{total_count} endpoints working")
    
    if success_count == total_count:
        print("🎉 All endpoints are working correctly!")
    else:
        print("⚠️  Some endpoints have issues. Check the backend server.")

if __name__ == "__main__":
    main() 