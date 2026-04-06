#!/usr/bin/env python3
"""
Database initialization script for OCP Predictive Maintenance System
"""

import sys
import os

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.app.database import init_db, engine
from backend.app import models

def init_database():
    """Initialize the database with all tables"""
    print("🔄 Initializing database...")
    
    try:
        # Create all tables
        models.Base.metadata.create_all(bind=engine)
        print("✅ Database tables created successfully!")
        
        # Initialize with some sample data if needed
        print("📊 Database ready for use!")
        
    except Exception as e:
        print(f"❌ Error initializing database: {str(e)}")
        sys.exit(1)

if __name__ == "__main__":
    init_database() 