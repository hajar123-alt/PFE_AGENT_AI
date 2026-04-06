import json
import sys
import os
import requests
from datetime import datetime
import time

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def load_sample_data(filename: str, sample_size: int = 1000, base_url: str = "http://localhost:8000"):
    """Load a sample of historical data from JSON file into the database via API"""
    
    print(f"📂 Loading sample data from {filename}...")
    
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        
        # Take only a sample of the data
        sample_data = data[:sample_size]
        total_records = len(sample_data)
        print(f"📊 Loading {total_records} sample records (out of {len(data)} total)")
        
        loaded_count = 0
        error_count = 0
        
        for i, record in enumerate(sample_data):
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
                    timeout=30
                )
                
                if response.status_code == 200:
                    loaded_count += 1
                else:
                    error_count += 1
                    print(f"❌ Error loading record: {response.status_code}")
                
                # Progress update every 50 records
                if (i + 1) % 50 == 0:
                    print(f"📈 Progress: {i + 1}/{total_records} records loaded")
                
                # Small delay to prevent overwhelming the server
                time.sleep(0.2)
                
            except Exception as e:
                error_count += 1
                if error_count <= 5:  # Only show first 5 errors
                    print(f"❌ Error processing record: {str(e)}")
        
        print(f"✅ Sample data loading completed!")
        print(f"📊 Successfully loaded: {loaded_count} records")
        print(f"❌ Errors: {error_count} records")
        
        return loaded_count, error_count
        
    except Exception as e:
        print(f"❌ Error loading sample data: {str(e)}")
        return 0, 0

def main():
    """Main function to load sample data"""
    print(" OCP Sample Data Loader")
    print("=" * 30)
    
    # Find the most recent historical data file
    data_files = [f for f in os.listdir('.') if f.startswith('historical_data_') and f.endswith('.json')]
    
    if not data_files:
        print("❌ No historical data files found!")
        return
    
    # Sort by modification time and get the most recent
    latest_file = max(data_files, key=os.path.getmtime)
    print(f"📁 Latest file: {latest_file}")
    
    # Ask user for sample size
    try:
        sample_size = int(input(f"\nEnter sample size (default 1000): ") or "1000")
    except ValueError:
        sample_size = 1000
    
    print(f"📊 Will load {sample_size} records from {latest_file}")
    
    # Ask user if they want to proceed
    choice = input(f"\nProceed? (y/n): ").lower().strip()
    
    if choice != 'y':
        print("❌ Loading cancelled")
        return
    
    # Load the sample data
    loaded, errors = load_sample_data(latest_file, sample_size)
    
    if loaded > 0:
        print(f"\n🎉 Successfully loaded {loaded} records into the database!")
        print("🔄 The dashboard should now show comprehensive data.")
        print("💡 You can load more data later if needed.")
    else:
        print("\n❌ Failed to load any records. Please check the backend is running.")

if __name__ == "__main__":
    main() 