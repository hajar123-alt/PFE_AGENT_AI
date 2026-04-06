#!/usr/bin/env python3
"""
Test script to check approve button functionality
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_approval_endpoint():
    """Test the approval endpoint functionality"""
    print("🧪 Testing Approval Button Functionality")
    print("=" * 50)
    
    # Step 1: Check if backend is running
    print("1. Checking backend status...")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            print("✅ Backend is running")
        else:
            print(f"❌ Backend returned status {response.status_code}")
            return
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        return
    
    # Step 2: Get approval requests
    print("\n2. Getting approval requests...")
    try:
        response = requests.get(f"{BASE_URL}/approval-requests", timeout=30)
        if response.status_code == 200:
            data = response.json()
            requests_list = data.get("approval_requests", [])
            print(f"✅ Found {len(requests_list)} approval requests")
            
            if not requests_list:
                print("ℹ️ No approval requests found. Creating a test request...")
                # Create a test approval request by running the workflow
                create_test_approval()
                time.sleep(5)  # Wait for processing
                
                # Try again
                response = requests.get(f"{BASE_URL}/approval-requests", timeout=30)
                if response.status_code == 200:
                    data = response.json()
                    requests_list = data.get("approval_requests", [])
                    print(f"✅ Now found {len(requests_list)} approval requests")
            
            if requests_list:
                # Find a pending request
                pending_requests = [req for req in requests_list if req["status"] == "PENDING"]
                if pending_requests:
                    test_request = pending_requests[0]
                    print(f"✅ Found pending request: {test_request['id']}")
                    
                    # Step 3: Test approve endpoint
                    print(f"\n3. Testing approve endpoint for request {test_request['id']}...")
                    approve_data = {
                        "approved": True,
                        "approver": "test_user",
                        "comments": "Test approval via API"
                    }
                    
                    approve_response = requests.post(
                        f"{BASE_URL}/approval-requests/{test_request['id']}/approve",
                        json=approve_data,
                        timeout=30
                    )
                    
                    print(f"Response status: {approve_response.status_code}")
                    print(f"Response headers: {dict(approve_response.headers)}")
                    
                    if approve_response.status_code == 200:
                        result = approve_response.json()
                        print(f"✅ Approval successful: {result}")
                        
                        # Step 4: Verify the request was updated
                        print("\n4. Verifying request was updated...")
                        time.sleep(2)
                        verify_response = requests.get(f"{BASE_URL}/approval-requests/{test_request['id']}", timeout=30)
                        if verify_response.status_code == 200:
                            updated_request = verify_response.json()
                            print(f"✅ Request status updated to: {updated_request['status']}")
                            print(f"✅ Approved by: {updated_request['approved_by']}")
                        else:
                            print(f"❌ Failed to verify request: {verify_response.status_code}")
                    else:
                        print(f"❌ Approval failed: {approve_response.status_code}")
                        try:
                            error_data = approve_response.json()
                            print(f"Error details: {error_data}")
                        except:
                            print(f"Error text: {approve_response.text}")
                else:
                    print("ℹ️ No pending requests found to test")
            else:
                print("ℹ️ No approval requests available for testing")
        else:
            print(f"❌ Failed to get approval requests: {response.status_code}")
    except Exception as e:
        print(f"❌ Error testing approval endpoint: {e}")

def create_test_approval():
    """Create a test approval request by triggering the workflow"""
    print("Creating test approval request...")
    try:
        # Trigger the workflow to create an approval request
        response = requests.post(f"{BASE_URL}/test-workflow", timeout=60)
        if response.status_code == 200:
            print("✅ Test workflow triggered successfully")
        else:
            print(f"❌ Failed to trigger workflow: {response.status_code}")
    except Exception as e:
        print(f"❌ Error triggering workflow: {e}")

def test_frontend_api_call():
    """Test the exact API call that the frontend makes"""
    print("\n🧪 Testing Frontend API Call Simulation")
    print("=" * 50)
    
    # Get a pending request
    try:
        response = requests.get(f"{BASE_URL}/approval-requests", timeout=30)
        if response.status_code == 200:
            data = response.json()
            requests_list = data.get("approval_requests", [])
            pending_requests = [req for req in requests_list if req["status"] == "PENDING"]
            
            if pending_requests:
                test_request = pending_requests[0]
                print(f"Testing with request: {test_request['id']}")
                
                # Simulate frontend API call
                frontend_data = {
                    "approved": True,
                    "approver": "user",
                    "comments": "Approved via UI"
                }
                
                print(f"Making POST request to: {BASE_URL}/approval-requests/{test_request['id']}/approve")
                print(f"Data: {json.dumps(frontend_data, indent=2)}")
                
                approve_response = requests.post(
                    f"{BASE_URL}/approval-requests/{test_request['id']}/approve",
                    json=frontend_data,
                    timeout=30,
                    headers={"Content-Type": "application/json"}
                )
                
                print(f"Response Status: {approve_response.status_code}")
                print(f"Response Headers: {dict(approve_response.headers)}")
                
                if approve_response.status_code == 200:
                    result = approve_response.json()
                    print(f"✅ Success: {json.dumps(result, indent=2)}")
                else:
                    print(f"❌ Error: {approve_response.status_code}")
                    print(f"Response: {approve_response.text}")
            else:
                print("No pending requests available for testing")
        else:
            print(f"Failed to get requests: {response.status_code}")
    except Exception as e:
        print(f"Error in frontend API test: {e}")

if __name__ == "__main__":
    test_approval_endpoint()
    test_frontend_api_call() 