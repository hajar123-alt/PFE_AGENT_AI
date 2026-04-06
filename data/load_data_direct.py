import json
import sys
import os
import sqlite3
from datetime import datetime
import time

# Add parent directory to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

def load_data_direct(filename: str, sample_size: int = 500):
    """Load data directly into the database to avoid API timeouts"""
    
    print(f"📂 Loading data directly from {filename}...")
    
    try:
        with open(filename, 'r') as f:
            data = json.load(f)
        
        # Take only a sample of the data
        sample_data = data[:sample_size]
        total_records = len(sample_data)
        print(f"📊 Loading {total_records} records (out of {len(data)} total)")
        
        # Connect to database
        db_path = os.path.join(os.path.dirname(__file__), '..', 'predictive_maintenance.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        loaded_count = 0
        error_count = 0
        
        for i, record in enumerate(sample_data):
            try:
                # Insert sensor data directly
                cursor.execute("""
                    INSERT INTO sensor_data 
                    (equipment_id, equipment_type, sensor_type, value, unit, location, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    record["equipment_id"],
                    record["equipment_type"],
                    record["sensor_type"],
                    record["value"],
                    record["unit"],
                    record.get("location", "Unknown"),
                    record.get("timestamp", datetime.now().isoformat())
                ))
                
                loaded_count += 1
                
                # Progress update every 50 records
                if (i + 1) % 50 == 0:
                    print(f"📈 Progress: {i + 1}/{total_records} records loaded")
                    conn.commit()  # Commit periodically
                
            except Exception as e:
                error_count += 1
                if error_count <= 5:  # Only show first 5 errors
                    print(f"❌ Error processing record: {str(e)}")
        
        # Final commit
        conn.commit()
        conn.close()
        
        print(f"✅ Direct data loading completed!")
        print(f"📊 Successfully loaded: {loaded_count} records")
        print(f"❌ Errors: {error_count} records")
        
        return loaded_count, error_count
        
    except Exception as e:
        print(f"❌ Error loading data: {str(e)}")
        return 0, 0

def main():
    """Main function to load data directly"""
    print("🛢️ Direct Data Loader")
    print("=" * 25)
    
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
        sample_size = int(input(f"\nEnter sample size (default 500): ") or "500")
    except ValueError:
        sample_size = 500
    
    print(f"📊 Will load {sample_size} records from {latest_file}")
    
    # Ask user if they want to proceed
    choice = input(f"\nProceed? (y/n): ").lower().strip()
    
    if choice != 'y':
        print("❌ Loading cancelled")
        return
    
    # Load the data
    loaded, errors = load_data_direct(latest_file, sample_size)
    
    if loaded > 0:
        print(f"\n🎉 Successfully loaded {loaded} records into the database!")
        print("🔄 The dashboard should now show comprehensive data.")
        print("💡 Refresh your dashboard to see the new data.")
    else:
        print("\n❌ Failed to load any records.")

if __name__ == "__main__":
    main() 