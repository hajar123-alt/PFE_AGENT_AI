import json
import sys
import os
import requests
from datetime import datetime
import time

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def load_historical_data(filename: str, base_url: str = "http://localhost:8000"):
    """Load historical data from JSON file into the database via API"""
    
    print(f"📂 Loading historical data from {filename}...")
    
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        
        total_records = len(data)
        print(f"📊 Found {total_records} records to load")
        
        # Load data in batches to avoid overwhelming the API
        batch_size = 10  # Reduced batch size
        loaded_count = 0
        error_count = 0
        
        for i in range(0, total_records, batch_size):
            batch = data[i:i + batch_size]
            
            for record in batch:
                try:
                    # Prepare the payload
                    payload = {
                        "equipment_id": record["equipment_id"],
                        "equipment_type": record["equipment_type"],
                        "sensor_type": record["sensor_type"],
                        "value": record["value"],
                        "unit": record["unit"],
                        "location": record.get("location", "Unknown")
                    }
                    
                    # Send to API
                    response = requests.post(
                        f"{base_url}/sensor-data",
                        json=payload,
                        timeout=30  # Increased timeout
                    )
                    
                    if response.status_code == 200:
                        loaded_count += 1
                    else:
                        error_count += 1
                        print(f"❌ Error loading record: {response.status_code}")
                    
                    # Small delay to prevent overwhelming the server
                    time.sleep(0.5)  # Increased delay
                    
                except Exception as e:
                    error_count += 1
                    print(f"❌ Error processing record: {str(e)}")
            
            # Progress update
            progress = min(i + batch_size, total_records)
            print(f"📈 Progress: {progress}/{total_records} records loaded ({loaded_count} successful, {error_count} errors)")
            
            # Add delay between batches
            time.sleep(2)
        
        print(f"✅ Historical data loading completed!")
        print(f"📊 Successfully loaded: {loaded_count} records")
        print(f"❌ Errors: {error_count} records")
        
        return loaded_count, error_count
        
    except Exception as e:
        print(f"❌ Error loading historical data: {str(e)}")
        return 0, 0

def main():
    """Main function to load historical data"""
    print("🛢️ Historical Data Loader")
    print("=" * 40)
    
    # Find the most recent historical data file
    data_files = [f for f in os.listdir('.') if f.startswith('historical_data_') and f.endswith('.json')]
    
    if not data_files:
        print("❌ No historical data files found!")
        return
    
    # Sort by modification time and get the most recent
    latest_file = max(data_files, key=os.path.getmtime)
    print(f"📁 Latest file: {latest_file}")
    
    # Ask user if they want to load this file
    choice = input(f"\nLoad {latest_file}? (y/n): ").lower().strip()
    
    if choice != 'y':
        print("❌ Loading cancelled")
        return
    
    # Load the data
    loaded, errors = load_historical_data(latest_file)
    
    if loaded > 0:
        print(f"\n🎉 Successfully loaded {loaded} records into the database!")
        print("🔄 The dashboard should now show comprehensive historical data.")
    else:
        print("\n❌ Failed to load any records. Please check the backend is running.")

if __name__ == "__main__":
    main() 