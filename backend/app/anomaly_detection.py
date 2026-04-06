import numpy as np
from typing import Dict, List, Tuple, Optional
from config.settings import settings
from datetime import datetime

class AnomalyDetector:
    def __init__(self):
        self.thresholds = {
            "vibration": {
                "normal_range": (0.0, settings.VIBRATION_THRESHOLD),
                "warning_range": (settings.VIBRATION_THRESHOLD, settings.VIBRATION_THRESHOLD * 1.5),
                "critical_range": (settings.VIBRATION_THRESHOLD * 1.5, float('inf'))
            },
            "temperature": {
                "normal_range": (20.0, settings.TEMPERATURE_THRESHOLD),
                "warning_range": (settings.TEMPERATURE_THRESHOLD, settings.TEMPERATURE_THRESHOLD * 1.1),
                "critical_range": (settings.TEMPERATURE_THRESHOLD * 1.1, float('inf'))
            },
            "pressure": {
                "normal_range": (10.0, settings.PRESSURE_THRESHOLD),
                "warning_range": (settings.PRESSURE_THRESHOLD, settings.PRESSURE_THRESHOLD * 1.2),
                "critical_range": (settings.PRESSURE_THRESHOLD * 1.2, float('inf'))
            },
            "flow_rate": {
                "normal_range": (settings.FLOW_RATE_THRESHOLD, 10.0),
                "warning_range": (settings.FLOW_RATE_THRESHOLD * 0.7, settings.FLOW_RATE_THRESHOLD),
                "critical_range": (0.0, settings.FLOW_RATE_THRESHOLD * 0.7)
            },
            "tank_level": {
                "normal_range": (20.0, 90.0),
                "warning_range": (10.0, 20.0),  # Low level warning
                "critical_range": (0.0, 10.0)   # Critical low level
            },
            "densite": {
                "normal_range": (0.0, 100.0),
                "warning_range": (100.0, 120.0),
                "critical_range": (120.0, float('inf'))
            },
            "niveau-de-huil": {
                "normal_range": (50.0, 150.0),
                "warning_range": (150.0, 200.0),
                "critical_range": (200.0, float('inf'))
            },
            "densite": {
                "normal_range": (0.0, 5.0),
                "warning_range": (5.0, 10.0),
                "critical_range": (10.0, float('inf'))
            }
        }
    
    def detect_anomaly(self, sensor_type: str, value: float, equipment_type: str, 
                      historical_data: List[float] = None) -> Dict:
        """
        Detect anomaly based on threshold and pattern analysis
        """
        anomaly_result = {
            "is_anomaly": False,
            "severity": "NORMAL",
            "anomaly_type": None,
            "description": "",
            "threshold_exceeded": None,
            "confidence": 0.0
        }
        
        # Check if sensor type is supported (case-insensitive)
        sensor_type_lower = sensor_type.lower()
        if sensor_type_lower not in self.thresholds:
            return anomaly_result
        
        thresholds = self.thresholds[sensor_type_lower]
        
        # Threshold-based detection
        severity, threshold_type = self._check_thresholds(value, thresholds)
        
        if severity != "NORMAL":
            anomaly_result.update({
                "is_anomaly": True,
                "severity": severity,
                "anomaly_type": "THRESHOLD_EXCEEDED",
                "threshold_exceeded": threshold_type,
                "confidence": 0.8
            })
            
            # Generate description based on sensor type and severity
            anomaly_result["description"] = self._generate_anomaly_description(
                sensor_type, value, severity, equipment_type
            )
        
        # Pattern-based detection (if historical data available)
        if historical_data and len(historical_data) >= 5:
            pattern_anomaly = self._detect_pattern_anomaly(value, historical_data)
            if pattern_anomaly["is_anomaly"]:
                anomaly_result.update(pattern_anomaly)
        
        return anomaly_result
    
    def _check_thresholds(self, value: float, thresholds: Dict) -> Tuple[str, str]:
        """Check which threshold range the value falls into"""
        normal_min, normal_max = thresholds["normal_range"]
        warning_min, warning_max = thresholds["warning_range"]
        critical_min, critical_max = thresholds["critical_range"]
        
        if critical_min <= value <= critical_max:
            return "CRITICAL", "critical_range"
        elif warning_min <= value <= warning_max:
            return "HIGH", "warning_range"
        elif normal_min <= value <= normal_max:
            return "NORMAL", "normal_range"
        else:
            return "MEDIUM", "out_of_range"
    
    def _detect_pattern_anomaly(self, current_value: float, 
                               historical_data: List[float]) -> Dict:
        """Detect anomalies based on statistical patterns"""
        if len(historical_data) < 5:
            return {"is_anomaly": False}
        
        # Calculate statistical measures
        mean = np.mean(historical_data)
        std = np.std(historical_data)
        
        # Z-score based detection
        z_score = abs((current_value - mean) / std) if std > 0 else 0
        
        if z_score > 3:  # 3-sigma rule
            return {
                "is_anomaly": True,
                "severity": "HIGH",
                "anomaly_type": "STATISTICAL_OUTLIER",
                "description": f"Value deviates significantly from normal pattern (Z-score: {z_score:.2f})",
                "confidence": min(z_score / 3, 1.0)
            }
        elif z_score > 2:
            return {
                "is_anomaly": True,
                "severity": "MEDIUM",
                "anomaly_type": "STATISTICAL_DEVIATION",
                "description": f"Value shows unusual deviation from normal pattern (Z-score: {z_score:.2f})",
                "confidence": z_score / 3
            }
        
        return {"is_anomaly": False}
    
    def _generate_anomaly_description(self, sensor_type: str, value: float, 
                                    severity: str, equipment_type: str) -> str:
        """Generate human-readable anomaly description"""
        sensor_type_lower = sensor_type.lower()
        descriptions = {
            "vibration": {
                "HIGH": f"Elevated vibration detected ({value:.2f}g). Possible bearing wear or misalignment in {equipment_type}.",
                "CRITICAL": f"Critical vibration levels ({value:.2f}g). Immediate inspection required for {equipment_type}."
            },
            "temperature": {
                "HIGH": f"High temperature reading ({value:.1f}°C). {equipment_type} may be overheating.",
                "CRITICAL": f"Critical temperature ({value:.1f}°C). Emergency shutdown may be required for {equipment_type}."
            },
            "pressure": {
                "HIGH": f"Pressure above normal range ({value:.1f} bar). Check {equipment_type} for blockages or leaks.",
                "CRITICAL": f"Critical pressure levels ({value:.1f} bar). Immediate attention required for {equipment_type}."
            },
            "flow_rate": {
                "HIGH": f"Flow rate below optimal range ({value:.2f} m³/h). Possible blockage in {equipment_type}.",
                "CRITICAL": f"Critical flow rate reduction ({value:.2f} m³/h). {equipment_type} may be failing."
            },
            "tank_level": {
                "HIGH": f"Tank level low ({value:.1f}%). Schedule refill for {equipment_type}.",
                "CRITICAL": f"Critical tank level ({value:.1f}%). Immediate refill required for {equipment_type}."
            },
            "power_consumption": {
                "HIGH": f"Elevated power consumption ({value:.1f}kW). {equipment_type} efficiency may be compromised.",
                "CRITICAL": f"Critical power consumption ({value:.1f}kW). {equipment_type} may be overloaded."
            }
        }
        
        return descriptions.get(sensor_type_lower, {}).get(severity, 
            f"{severity} anomaly detected in {sensor_type}: {value}")

# Initialize global anomaly detector
anomaly_detector = AnomalyDetector()
