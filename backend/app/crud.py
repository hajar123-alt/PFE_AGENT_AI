from sqlalchemy.orm import Session
from backend.app import models
from datetime import datetime, timedelta
from typing import List, Optional

def create_sensor_data(db: Session, equipment_id: str, equipment_type: str,
                      sensor_type: str, value: float, unit: str, location: str):
    """Create new sensor data entry"""
    db_sensor_data = models.SensorData(
        equipment_id=equipment_id,
        equipment_type=equipment_type,
        sensor_type=sensor_type,
        value=value,
        unit=unit,
        location=location
    )
    db.add(db_sensor_data)
    db.commit()
    db.refresh(db_sensor_data)
    return db_sensor_data

def get_recent_sensor_data(db: Session, equipment_id: str = None, hours: int = 24):
    """Get recent sensor data for equipment"""
    query = db.query(models.SensorData)
    if equipment_id:
        query = query.filter(models.SensorData.equipment_id == equipment_id)
    cutoff_time = datetime.now() - timedelta(hours=hours)
    query = query.filter(models.SensorData.timestamp >= cutoff_time)
    return query.order_by(models.SensorData.timestamp.desc()).all()

def create_anomaly_alert(db: Session, equipment_id: str, equipment_type: str,
                        sensor_type: str, anomaly_type: str, severity: str,
                        current_value: float, threshold_value: float, description: str):
    """Create new anomaly alert"""
    db_alert = models.AnomalyAlert(
        equipment_id=equipment_id,
        equipment_type=equipment_type,
        sensor_type=sensor_type,
        anomaly_type=anomaly_type,
        severity=severity,
        current_value=current_value,
        threshold_value=threshold_value,
        description=description
    )
    db.add(db_alert)
    db.commit()
    db.refresh(db_alert)
    return db_alert

def get_active_alerts(db: Session, limit: int = 50):
    """Get active (unresolved) alerts"""
    return db.query(models.AnomalyAlert).filter(
        models.AnomalyAlert.resolved == False
    ).order_by(models.AnomalyAlert.timestamp.desc()).limit(limit).all()

def create_maintenance_ticket(db: Session, equipment_id: str, equipment_type: str,
                             alert_id: int, ticket_type: str, priority: str,
                             title: str, description: str, ai_recommendation: str):
    """Create new maintenance ticket"""
    db_ticket = models.MaintenanceTicket(
        equipment_id=equipment_id,
        equipment_type=equipment_type,
        alert_id=alert_id,
        ticket_type=ticket_type,
        priority=priority,
        title=title,
        description=description,
        ai_recommendation=ai_recommendation
    )
    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)
    return db_ticket

def get_maintenance_tickets(db: Session, status: str = None, limit: int = 50):
    """Get maintenance tickets"""
    query = db.query(models.MaintenanceTicket)
    if status:
        query = query.filter(models.MaintenanceTicket.status == status)
    return query.order_by(models.MaintenanceTicket.created_at.desc()).limit(limit).all()

def close_maintenance_ticket(db: Session, ticket_id: int, resolution: str = None, closed_by: str = "user"):
    """
    Close a maintenance ticket — sets status to CLOSED.
    NEW FUNCTION: missing from original crud.py
    """
    ticket = db.query(models.MaintenanceTicket).filter(
        models.MaintenanceTicket.id == ticket_id
    ).first()
    if ticket:
        ticket.status = "CLOSED"
        ticket.updated_at = datetime.now()
        if resolution and hasattr(ticket, 'resolution'):
            ticket.resolution = resolution
        db.commit()
        db.refresh(ticket)
    return ticket

def save_chat_message(db: Session, session_id: str, user_message: str,
                     bot_response: str, response_time: float):
    """Save chat conversation"""
    db_chat = models.ChatHistory(
        session_id=session_id,
        user_message=user_message,
        bot_response=bot_response,
        response_time=response_time
    )
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat

def get_chat_history(db: Session, session_id: str, limit: int = 20):
    """Get chat history for session"""
    return db.query(models.ChatHistory).filter(
        models.ChatHistory.session_id == session_id
    ).order_by(models.ChatHistory.timestamp.desc()).limit(limit).all()

def get_equipment_health_summary(db: Session):
    """Get overall equipment health summary"""
    total_equipment = db.query(models.SensorData.equipment_id).distinct().count()
    active_alerts = db.query(models.AnomalyAlert).filter(
        models.AnomalyAlert.resolved == False
    ).count()
    open_tickets = db.query(models.MaintenanceTicket).filter(
        models.MaintenanceTicket.status == "OPEN"
    ).count()
    return {
        "total_equipment": total_equipment,
        "active_alerts": active_alerts,
        "open_tickets": open_tickets,
        "healthy_equipment": max(0, total_equipment - active_alerts)
    }

# ─────────────────────────────────────────────────────────
#  APPROVAL REQUEST CRUD
# ─────────────────────────────────────────────────────────

def create_approval_request(db: Session, request_id: str, approval_type: str,
                            equipment_id: str, equipment_type: str, title: str,
                            description: str, urgency_level: str, estimated_impact: str,
                            ai_recommendation: str, status: str, created_at: datetime,
                            expires_at: datetime, approved_by: str = None,
                            approved_at: datetime = None):
    """Create new approval request"""
    db_approval = models.ApprovalRequest(
        id=request_id,
        approval_type=approval_type,
        equipment_id=equipment_id,
        equipment_type=equipment_type,
        title=title,
        description=description,
        urgency_level=urgency_level,
        estimated_impact=estimated_impact,
        ai_recommendation=ai_recommendation,
        status=status,
        created_at=created_at,
        expires_at=expires_at,
        approved_by=approved_by,
        approved_at=approved_at
    )
    db.add(db_approval)
    db.commit()
    db.refresh(db_approval)
    return db_approval

def get_approval_request(db: Session, request_id: str):
    """Get approval request by ID"""
    return db.query(models.ApprovalRequest).filter(
        models.ApprovalRequest.id == request_id
    ).first()

def get_pending_approval_requests(db: Session, equipment_id: str = None, limit: int = 50):
    """Get ONLY PENDING approval requests"""
    query = db.query(models.ApprovalRequest).filter(
        models.ApprovalRequest.status == "PENDING"
    )
    if equipment_id:
        query = query.filter(models.ApprovalRequest.equipment_id == equipment_id)
    return query.order_by(models.ApprovalRequest.created_at.desc()).limit(limit).all()


# ══════════════════════════════════════════════════════════
#  NEW FUNCTION — THIS IS WHAT WAS MISSING
#  Returns ALL requests, or filters by status when provided.
#  This is the root cause fix for the APPROVED tab showing 0.
# ══════════════════════════════════════════════════════════
def get_approval_requests_by_status(
    db: Session,
    status: str = None,
    equipment_id: str = None,
    limit: int = 200
) -> list:
    """
    Fetch approval requests filtered by status.
    If status is None or 'All', returns ALL requests regardless of status.
    This replaces the broken inline logic in main.py that returned [] for non-PENDING.
    """
    query = db.query(models.ApprovalRequest)

    # Filter by status only when explicitly provided and not 'All'
    if status and status.upper() not in ("ALL", ""):
        query = query.filter(models.ApprovalRequest.status == status.upper())

    if equipment_id:
        query = query.filter(models.ApprovalRequest.equipment_id == equipment_id)

    return query.order_by(models.ApprovalRequest.created_at.desc()).limit(limit).all()


def update_approval_status(db: Session, request_id: str, status: str,
                           approver: str, comments: str = None):
    """Update approval request status"""
    approval = get_approval_request(db, request_id)
    if approval:
        approval.status = status
        approval.approved_by = approver
        approval.approved_at = datetime.now()
        if comments:
            approval.rejection_reason = comments
        db.commit()
        db.refresh(approval)
    return approval

# ─────────────────────────────────────────────────────────
#  AGENT ACTION LOG CRUD
# ─────────────────────────────────────────────────────────

def log_agent_action(db: Session, agent_id: str, action_type: str, equipment_id: str,
                    action_data: dict, confidence_score: float = None,
                    human_override: bool = False, override_reason: str = None,
                    execution_time: float = 0.0, success: bool = True,
                    error_message: str = None):
    """Log agent action for learning and auditing"""
    db_action = models.AgentActionLog(
        agent_id=agent_id,
        action_type=action_type,
        equipment_id=equipment_id,
        action_data=str(action_data),
        confidence_score=confidence_score,
        human_override=human_override,
        override_reason=override_reason,
        execution_time=execution_time,
        success=success,
        error_message=error_message
    )
    db.add(db_action)
    db.commit()
    db.refresh(db_action)
    return db_action

def get_agent_actions(db: Session, agent_id: str = None, action_type: str = None,
                     equipment_id: str = None, limit: int = 100):
    """Get agent action logs"""
    query = db.query(models.AgentActionLog)
    if agent_id:
        query = query.filter(models.AgentActionLog.agent_id == agent_id)
    if action_type:
        query = query.filter(models.AgentActionLog.action_type == action_type)
    if equipment_id:
        query = query.filter(models.AgentActionLog.equipment_id == equipment_id)
    return query.order_by(models.AgentActionLog.timestamp.desc()).limit(limit).all()

# ─────────────────────────────────────────────────────────
#  LEARNING FEEDBACK CRUD
# ─────────────────────────────────────────────────────────

def save_learning_feedback(db: Session, agent_action_id: int, feedback_type: str,
                          feedback_data: dict, provided_by: str, impact_score: float = None):
    """Save learning feedback for agent improvement"""
    db_feedback = models.LearningFeedback(
        agent_action_id=agent_action_id,
        feedback_type=feedback_type,
        feedback_data=str(feedback_data),
        provided_by=provided_by,
        impact_score=impact_score
    )
    db.add(db_feedback)
    db.commit()
    db.refresh(db_feedback)
    return db_feedback

def get_learning_feedback(db: Session, agent_action_id: int = None,
                         feedback_type: str = None, limit: int = 100):
    """Get learning feedback"""
    query = db.query(models.LearningFeedback)
    if agent_action_id:
        query = query.filter(models.LearningFeedback.agent_action_id == agent_action_id)
    if feedback_type:
        query = query.filter(models.LearningFeedback.feedback_type == feedback_type)
    return query.order_by(models.LearningFeedback.timestamp.desc()).limit(limit).all()