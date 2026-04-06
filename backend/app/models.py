from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text
from sqlalchemy.sql import func
from backend.app.database import Base
from datetime import datetime
from typing import Optional

class SensorData(Base):
    __tablename__ = "sensor_data"
    
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(String, index=True)
    equipment_type = Column(String, index=True)
    sensor_type = Column(String, index=True)
    value = Column(Float)
    unit = Column(String)
    timestamp = Column(DateTime, default=func.now())
    location = Column(String)
    
class AnomalyAlert(Base):
    __tablename__ = "anomaly_alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(String, index=True)
    equipment_type = Column(String)
    sensor_type = Column(String)
    anomaly_type = Column(String)
    severity = Column(String)  # LOW, MEDIUM, HIGH, CRITICAL
    current_value = Column(Float)
    threshold_value = Column(Float)
    description = Column(Text)
    timestamp = Column(DateTime, default=func.now())
    resolved = Column(Boolean, default=False)
    
class MaintenanceTicket(Base):
    __tablename__ = "maintenance_tickets"
    
    id = Column(Integer, primary_key=True, index=True)
    equipment_id = Column(String, index=True)
    equipment_type = Column(String)
    alert_id = Column(Integer)
    ticket_type = Column(String)  # PREVENTIVE, CORRECTIVE, EMERGENCY
    priority = Column(String)     # LOW, MEDIUM, HIGH, CRITICAL
    title = Column(String)
    description = Column(Text)
    ai_recommendation = Column(Text)
    status = Column(String, default="OPEN")  # OPEN, IN_PROGRESS, CLOSED
    created_by = Column(String, default="AI_AGENT")
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
class ChatHistory(Base):
    __tablename__ = "chat_history"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    user_message = Column(Text)
    bot_response = Column(Text)
    timestamp = Column(DateTime, default=func.now())
    response_time = Column(Float)  # in seconds

class ApprovalRequest(Base):
    __tablename__ = "approval_requests"
    
    id = Column(String, primary_key=True, index=True)  # UUID
    approval_type = Column(String, index=True)  # CRITICAL_MAINTENANCE, EQUIPMENT_SHUTDOWN, etc.
    equipment_id = Column(String, index=True)
    equipment_type = Column(String)
    title = Column(String)
    description = Column(Text)
    urgency_level = Column(String)  # LOW, MEDIUM, HIGH, CRITICAL
    estimated_impact = Column(Text)
    ai_recommendation = Column(Text)
    status = Column(String, default="PENDING")  # PENDING, APPROVED, REJECTED, EXPIRED, AUTO_APPROVED
    requested_by = Column(String, default="AI_AGENT")
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    rejection_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=func.now())
    expires_at = Column(DateTime)
    auto_approval_threshold = Column(Float, nullable=True)
    ai_confidence = Column(Float, nullable=True)

class AgentActionLog(Base):
    __tablename__ = "agent_action_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String, index=True)  # Identifier for the agent
    action_type = Column(String, index=True)  # ANOMALY_DETECTION, ALERT_GENERATION, TICKET_CREATION, etc.
    equipment_id = Column(String, index=True)
    action_data = Column(Text)  # JSON string of action details
    confidence_score = Column(Float, nullable=True)
    human_override = Column(Boolean, default=False)
    override_reason = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=func.now())
    execution_time = Column(Float)  # in seconds
    success = Column(Boolean, default=True)
    error_message = Column(Text, nullable=True)

class LearningFeedback(Base):
    __tablename__ = "learning_feedback"
    
    id = Column(Integer, primary_key=True, index=True)
    agent_action_id = Column(Integer, index=True)  # Reference to agent action
    feedback_type = Column(String)  # APPROVAL, REJECTION, CORRECTION, ENHANCEMENT
    feedback_data = Column(Text)  # JSON string of feedback details
    provided_by = Column(String)  # User who provided feedback
    timestamp = Column(DateTime, default=func.now())
    impact_score = Column(Float, nullable=True)  # How much this feedback should impact learning
