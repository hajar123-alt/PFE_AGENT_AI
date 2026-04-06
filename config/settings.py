import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Settings:
    # OpenAI Configuration
    # OPENAI_API_KEY: str = os.getenv("", "")
    
    # Database Configuration
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./predictive_maintenance_OCP.db")
    
    # Application Configuration
    APP_NAME: str = os.getenv("APP_NAME", "OCP Predictive Maintenance MVP")
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Anomaly Detection Thresholds
    VIBRATION_THRESHOLD: float = float(os.getenv("VIBRATION_THRESHOLD", "4.5"))
    TEMPERATURE_THRESHOLD: float = float(os.getenv("TEMPERATURE_THRESHOLD", "90"))
    PRESSURE_THRESHOLD: float = float(os.getenv("PRESSURE_THRESHOLD", "5100"))
    FLOW_RATE_THRESHOLD: float = float(os.getenv("FLOW_RATE_THRESHOLD", "5200"))
    
    # Data Simulation Configuration
    SIMULATION_INTERVAL: int = int(os.getenv("SIMULATION_INTERVAL", "5"))
    DATA_POINTS_PER_BATCH: int = int(os.getenv("DATA_POINTS_PER_BATCH", "10"))
    
    # Equipment Types
    EQUIPMENT_TYPES = ["AGITATEUR_HEAD-STATION", "POMPE_TRAIN_B_HEAD-STATION", "TANK_HEAD-STATION", "POMPE_TRAIN_B_HEAD-STATION", "Pipeline_HEAD-STATION_TO_TERMINAL"]
    
    # Sensor Types
    SENSOR_TYPES = [
        "vibration", "temperature", "pressure", "flow_rate", 
        "tank_level", "densite", "niveau-de-huil", "vitesse"
    ]

settings = Settings()

