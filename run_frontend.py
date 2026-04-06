#!/usr/bin/env python3
"""
Script to run the Streamlit frontend application
"""
import subprocess
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def main():
    print("🚀 Starting OCP Predictive Maintenance Dashboard...")
    print("🌐 Dashboard will be available at: http://localhost:8501")
    print("\n🛑 Press Ctrl+C to stop the dashboard")
    
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", 
            "frontend/streamlit_app.py",
            "--server.port=8502",
            "--server.address=0.0.0.0"
        ])
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped by user")
    except Exception as e:
        print(f"❌ Error starting dashboard: {str(e)}")

if __name__ == "__main__":
    main()
