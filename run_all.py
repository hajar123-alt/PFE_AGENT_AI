#!/usr/bin/env python3
import subprocess
import time
import sys

def run_backend():
    print("🚀 Starting Backend API on http://localhost:8000 ...")
    return subprocess.Popen([
        sys.executable,
        "run_backend.py"
    ])

def run_frontend():
    print("🚀 Starting Frontend Dashboard on http://localhost:8501 ...")
    return subprocess.Popen([
        sys.executable,
        "run_frontend.py"
    ])

def run_simulation():
    print("🔄 Starting Data Simulation Service...")
    return subprocess.Popen([
        sys.executable,
        "data/sensor_data_simulator.py"   # <-- chemin correct
    ])

def main():
    print("\n🔥 Launching Backend + Frontend + Data Simulation...\n")

    # Start backend
    backend = run_backend()
    time.sleep(2)

    # Start simulation
    simulation = run_simulation()
    time.sleep(1)

    # Start frontend
    frontend = run_frontend()

    print("\n🟢 All Services Running:")
    print("📡 Backend     → http://localhost:8000")
    print("📊 Simulation  → running (data/sensor_data_simulator.py)")
    print("🌐 Frontend    → http://localhost:8501")
    print("\n🛑 Press CTRL+C to stop everything\n")

    try:
        backend.wait()
        simulation.wait()
        frontend.wait()
    except KeyboardInterrupt:
        print("\n🛑 Stopping all services...")
        backend.terminate()
        simulation.terminate()
        frontend.terminate()

if __name__ == "__main__":
    main()