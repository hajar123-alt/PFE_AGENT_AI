from fastapi import FastAPI, HTTPException, Depends, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List, Dict, Any, Optional
from pydantic import BaseModel
import time
import uuid
from datetime import datetime

from backend.app.database import get_db, init_db
from backend.app import crud, models
from backend.app.agent_service import maintenance_agent
from backend.app.llm_service import llm_service
from backend.app.human_approval_service import human_approval_service
from backend.app.adaptive_learning_service import adaptive_learning_service
from config.settings import settings

# Initialize database
init_db()

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-Powered Predictive Maintenance System for OCP Industry",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────
#  PYDANTIC MODELS
# ─────────────────────────────────────────────────────────

class SensorDataInput(BaseModel):
    equipment_id: str
    equipment_type: str
    sensor_type: str
    value: float
    unit: str
    location: Optional[str] = "Unknown"

class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str
    response_time: float

class ApprovalRequestInput(BaseModel):
    approved: bool
    approver: str
    comments: Optional[str] = None

class CloseTicketInput(BaseModel):
    resolution: Optional[str] = "Clôturé via interface"
    closed_by: Optional[str] = "user"

class LearningFeedbackInput(BaseModel):
    agent_action_id: int
    feedback_type: str
    feedback_data: Dict[str, Any]
    provided_by: str
    impact_score: Optional[float] = 1.0

# ─────────────────────────────────────────────────────────
#  HELPER: serialize approval request record
# ─────────────────────────────────────────────────────────

def _serialize_approval(req) -> dict:
    """Convert an ApprovalRequest ORM object to a dict safe for JSON."""
    return {
        "id":               req.id,
        "approval_type":    req.approval_type,
        "equipment_id":     req.equipment_id,
        "equipment_type":   getattr(req, "equipment_type", ""),
        "title":            req.title,
        "description":      req.description,
        "urgency_level":    req.urgency_level,
        "estimated_impact": req.estimated_impact,
        "ai_recommendation":req.ai_recommendation,
        "status":           req.status,           # ← the real DB status (APPROVED / REJECTED / …)
        "requested_by":     getattr(req, "requested_by", "AI_AGENT"),
        "approved_by":      req.approved_by,
        "approved_at":      req.approved_at,
        "rejection_reason": getattr(req, "rejection_reason", None),
        "created_at":       req.created_at,
        "expires_at":       req.expires_at,
    }

# ─────────────────────────────────────────────────────────
#  BASIC ROUTES
# ─────────────────────────────────────────────────────────

@app.get("/")
async def root():
    return {"message": "OCP Predictive Maintenance API", "version": "1.0.0", "status": "operational"}

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "services": {
            "database": "operational",
            "llm_service": "operational" if llm_service else "unavailable",
            "anomaly_detection": "operational"
        }
    }

# ─────────────────────────────────────────────────────────
#  SENSOR DATA
# ─────────────────────────────────────────────────────────

@app.post("/sensor-data")
async def receive_sensor_data(
    sensor_data: SensorDataInput,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    try:
        sensor_dict = sensor_data.dict()
        background_tasks.add_task(process_sensor_data_async, sensor_dict)
        return {
            "status": "accepted",
            "message": "Sensor data received and queued for processing",
            "equipment_id": sensor_data.equipment_id,
            "timestamp": time.time()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing sensor data: {str(e)}")

async def process_sensor_data_async(sensor_data: Dict[str, Any]):
    try:
        result = maintenance_agent.process_sensor_data(sensor_data)
        print(f"Sensor data processing result: {result}")
    except Exception as e:
        print(f"Error in async sensor data processing: {str(e)}")

# ─────────────────────────────────────────────────────────
#  EQUIPMENT
# ─────────────────────────────────────────────────────────

@app.get("/equipment/{equipment_id}/status")
async def get_equipment_status(equipment_id: str, db: Session = Depends(get_db)):
    try:
        recent_data = crud.get_recent_sensor_data(db, equipment_id, hours=1)
        all_alerts = crud.get_active_alerts(db)
        equipment_alerts = [a for a in all_alerts if a.equipment_id == equipment_id]
        all_tickets = crud.get_maintenance_tickets(db, status="OPEN")
        equipment_tickets = [t for t in all_tickets if t.equipment_id == equipment_id]
        return {
            "equipment_id": equipment_id,
            "status": "ALERT" if equipment_alerts else "NORMAL",
            "recent_readings": len(recent_data),
            "active_alerts": len(equipment_alerts),
            "open_tickets": len(equipment_tickets),
            "last_update": recent_data[0].timestamp if recent_data else None,
            "alerts": [
                {"id": a.id, "severity": a.severity, "sensor_type": a.sensor_type,
                 "description": a.description, "timestamp": a.timestamp,
                 "current_value": a.current_value, "threshold_value": a.threshold_value}
                for a in equipment_alerts[:5]
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving equipment status: {str(e)}")

@app.get("/equipment/{equipment_id}/explain-anomaly/{alert_id}")
async def explain_anomaly(equipment_id: str, alert_id: int, db: Session = Depends(get_db)):
    try:
        alert = db.query(models.AnomalyAlert).filter(models.AnomalyAlert.id == alert_id).first()
        if not alert:
            raise HTTPException(status_code=404, detail="Alert not found")
        if llm_service:
            anomaly_data = {"equipment_type": alert.equipment_type, "sensor_type": alert.sensor_type,
                            "current_value": alert.current_value, "threshold_value": alert.threshold_value,
                            "severity": alert.severity}
            explanation = llm_service.explain_anomaly(anomaly_data)
        else:
            explanation = f"Alert: {alert.description}. AI explanation service is currently unavailable."
        return {"alert_id": alert_id, "equipment_id": equipment_id, "explanation": explanation,
                "alert_details": {"sensor_type": alert.sensor_type, "current_value": alert.current_value,
                                  "threshold_value": alert.threshold_value, "severity": alert.severity,
                                  "timestamp": alert.timestamp}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error explaining anomaly: {str(e)}")

# ─────────────────────────────────────────────────────────
#  ALERTS
# ─────────────────────────────────────────────────────────

@app.get("/alerts")
async def get_active_alerts(limit: int = 50, db: Session = Depends(get_db)):
    try:
        alerts = crud.get_active_alerts(db, limit)
        return {
            "total_alerts": len(alerts),
            "alerts": [
                {"id": a.id, "equipment_id": a.equipment_id, "equipment_type": a.equipment_type,
                 "sensor_type": a.sensor_type, "severity": a.severity, "current_value": a.current_value,
                 "threshold_value": a.threshold_value, "description": a.description,
                 "timestamp": a.timestamp, "resolved": a.resolved}
                for a in alerts
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving alerts: {str(e)}")

# ─────────────────────────────────────────────────────────
#  MAINTENANCE TICKETS
# ─────────────────────────────────────────────────────────

@app.get("/maintenance-tickets")
async def get_maintenance_tickets(
    status: Optional[str] = None,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    try:
        tickets = crud.get_maintenance_tickets(db, status, limit)
        return {
            "total_tickets": len(tickets),
            "tickets": [
                {"id": t.id, "equipment_id": t.equipment_id, "equipment_type": t.equipment_type,
                 "title": t.title, "description": t.description, "priority": t.priority,
                 "status": t.status, "ticket_type": t.ticket_type,
                 "ai_recommendation": t.ai_recommendation,
                 "created_at": t.created_at, "updated_at": t.updated_at}
                for t in tickets
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving maintenance tickets: {str(e)}")


# ══════════════════════════════════════════════════════════
#  NEW ENDPOINT: Close a maintenance ticket
#  Fixes the missing close-ticket functionality
# ══════════════════════════════════════════════════════════
@app.post("/maintenance-tickets/{ticket_id}/close")
async def close_ticket(
    ticket_id: int,
    close_input: CloseTicketInput,
    db: Session = Depends(get_db)
):
    """
    Close a maintenance ticket.
    Sets status to CLOSED and records resolution and who closed it.
    """
    try:
        ticket = crud.close_maintenance_ticket(
            db=db,
            ticket_id=ticket_id,
            resolution=close_input.resolution,
            closed_by=close_input.closed_by
        )
        if not ticket:
            raise HTTPException(status_code=404, detail=f"Ticket {ticket_id} not found")
        return {
            "status": "success",
            "message": f"Ticket {ticket_id} closed successfully",
            "ticket_id": ticket_id,
            "new_status": "CLOSED",
            "closed_at": datetime.now().isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error closing ticket: {str(e)}")

# ─────────────────────────────────────────────────────────
#  CHAT
# ─────────────────────────────────────────────────────────

@app.post("/chat", response_model=ChatResponse)
async def chat_with_ai(chat_input: ChatMessage, db: Session = Depends(get_db)):
    start_time = time.time()
    try:
        session_id = chat_input.session_id or str(uuid.uuid4())
        context = await get_system_context(db)
        if llm_service:
            bot_response = llm_service.chat_response(chat_input.message, context)
        else:
            bot_response = "AI service unavailable. Please check your OpenAI API configuration."
        response_time = time.time() - start_time
        crud.save_chat_message(db=db, session_id=session_id, user_message=chat_input.message,
                               bot_response=bot_response, response_time=response_time)
        return ChatResponse(response=bot_response, session_id=session_id, response_time=response_time)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing chat message: {str(e)}")

@app.get("/dashboard/summary")
async def get_dashboard_summary(db: Session = Depends(get_db)):
    try:
        health_summary = crud.get_equipment_health_summary(db)
        recent_alerts = crud.get_active_alerts(db, limit=10)
        recent_data = crud.get_recent_sensor_data(db, hours=1)
        return {
            "equipment_health": health_summary,
            "recent_alerts": [
                {"equipment_id": a.equipment_id, "severity": a.severity,
                 "sensor_type": a.sensor_type, "description": a.description, "timestamp": a.timestamp}
                for a in recent_alerts
            ],
            "data_points_last_hour": len(recent_data),
            "system_status": "operational",
            "last_updated": time.time()
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving dashboard summary: {str(e)}")

async def get_system_context(db: Session) -> Dict[str, Any]:
    try:
        health_summary = crud.get_equipment_health_summary(db)
        recent_alerts = crud.get_active_alerts(db, limit=5)
        return {
            "total_equipment": health_summary["total_equipment"],
            "active_alerts": health_summary["active_alerts"],
            "recent_alert_summaries": [
                f"{a.equipment_id}: {a.severity} {a.sensor_type} anomaly" for a in recent_alerts
            ]
        }
    except:
        return {}

# ─────────────────────────────────────────────────────────
#  APPROVAL REQUESTS
#  ROOT CAUSE FIX: use get_approval_requests_by_status
#  instead of the broken inline logic that returned [] for non-PENDING
# ─────────────────────────────────────────────────────────

@app.get("/approval-requests")
async def get_approval_requests(
    status: Optional[str] = None,
    equipment_id: Optional[str] = None,
    limit: int = 200,                         # ← increased default limit
    db: Session = Depends(get_db)
):
    """
    Get approval requests.

    BUG FIX vs original:
    Original code:
        if status == "PENDING":
            requests = crud.get_pending_approval_requests(...)
        else:
            requests = []   ← returned EMPTY for APPROVED/REJECTED/etc.

    Fixed: delegates to get_approval_requests_by_status which queries
    the DB correctly for every status value.
    """
    try:
        # Normalize "All" → None so we skip the status filter
        effective_status = None if (status is None or status.upper() == "ALL") else status

        requests = crud.get_approval_requests_by_status(
            db=db,
            status=effective_status,
            equipment_id=equipment_id,
            limit=limit
        )

        return {
            "total_requests": len(requests),
            "approval_requests": [_serialize_approval(r) for r in requests]
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving approval requests: {str(e)}")


@app.post("/approval-requests/{request_id}/approve")
async def process_approval(
    request_id: str,
    approval_input: ApprovalRequestInput,
    db: Session = Depends(get_db)
):
    """
    Process an approval decision (approve or reject).
    After this call the status in the DB changes from PENDING → APPROVED or REJECTED.
    """
    try:
        success = human_approval_service.process_approval(
            request_id=request_id,
            approved=approval_input.approved,
            approver=approval_input.approver,
            comments=approval_input.comments
        )
        if success:
            decision = "approved" if approval_input.approved else "rejected"
            return {
                "status": "success",
                "message": f"Approval request {request_id} {decision} successfully",
                "request_id": request_id,
                "decision": decision,
                "approver": approval_input.approver,
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to process approval — check request status")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing approval: {str(e)}")


@app.get("/approval-requests/{request_id}")
async def get_approval_request(request_id: str, db: Session = Depends(get_db)):
    try:
        req = crud.get_approval_request(db, request_id)
        if not req:
            raise HTTPException(status_code=404, detail="Approval request not found")
        return _serialize_approval(req)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving approval request: {str(e)}")

# ─────────────────────────────────────────────────────────
#  AI LEARNING
# ─────────────────────────────────────────────────────────

@app.get("/ai-learning/summary")
async def get_ai_learning_summary(db: Session = Depends(get_db)):
    try:
        agent_id = "maintenance_agent"
        performance = adaptive_learning_service.analyze_agent_performance(agent_id, time_window=24)
        learning_summary = adaptive_learning_service.get_learning_summary()
        recommendations = adaptive_learning_service.generate_learning_recommendations(agent_id)
        return {
            "success_rate": performance.get("success_rate", 0.0),
            "human_override_rate": performance.get("human_override_rate", 0.0),
            "average_confidence": performance.get("average_confidence", 0.0),
            "positive_feedback_rate": performance.get("positive_feedback_rate", 0.0),
            "confidence_thresholds": learning_summary.get("confidence_thresholds", {}),
            "recommendations": recommendations,
            "total_agents_tracked": learning_summary.get("total_agents_tracked", 0),
            "learning_rate": learning_summary.get("learning_rate", 0.1)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving AI learning summary: {str(e)}")

@app.get("/ai-learning/feedback")
async def get_learning_feedback(limit: int = 50, db: Session = Depends(get_db)):
    try:
        feedback = crud.get_learning_feedback(db, limit=limit)
        return {
            "total_feedback": len(feedback),
            "feedback": [
                {"id": f.id, "agent_action_id": f.agent_action_id, "feedback_type": f.feedback_type,
                 "feedback_data": f.feedback_data, "provided_by": f.provided_by,
                 "timestamp": f.timestamp, "impact_score": f.impact_score}
                for f in feedback
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving learning feedback: {str(e)}")

@app.post("/ai-learning/feedback")
async def submit_learning_feedback(feedback_input: LearningFeedbackInput, db: Session = Depends(get_db)):
    try:
        adaptive_learning_service.learn_from_feedback(
            agent_action_id=feedback_input.agent_action_id,
            feedback_type=feedback_input.feedback_type,
            feedback_data=feedback_input.feedback_data,
            impact_score=feedback_input.impact_score
        )
        return {"status": "success", "message": "Feedback submitted successfully",
                "feedback_id": feedback_input.agent_action_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error submitting feedback: {str(e)}")

@app.get("/ai-learning/performance-report")
async def get_performance_report(time_window: int = 24, db: Session = Depends(get_db)):
    try:
        agent_id = "maintenance_agent"
        performance = adaptive_learning_service.analyze_agent_performance(agent_id, time_window)
        learning_summary = adaptive_learning_service.get_learning_summary()
        feedback = crud.get_learning_feedback(db, limit=100)
        actions = crud.get_agent_actions(db, agent_id=agent_id, limit=100)
        return {
            "generated_at": datetime.now().isoformat(),
            "time_window_hours": time_window,
            "agent_id": agent_id,
            "performance_metrics": performance,
            "learning_summary": learning_summary,
            "recent_feedback": [
                {"feedback_type": f.feedback_type, "provided_by": f.provided_by,
                 "timestamp": f.timestamp.isoformat(), "impact_score": f.impact_score}
                for f in feedback
            ],
            "recent_actions": [
                {"action_type": a.action_type, "equipment_id": a.equipment_id, "success": a.success,
                 "confidence_score": a.confidence_score, "human_override": a.human_override,
                 "timestamp": a.timestamp.isoformat(), "execution_time": a.execution_time}
                for a in actions
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating performance report: {str(e)}")

@app.get("/ai-learning/agent-actions")
async def get_agent_actions(
    agent_id: Optional[str] = None, action_type: Optional[str] = None,
    equipment_id: Optional[str] = None, limit: int = 100, db: Session = Depends(get_db)
):
    try:
        actions = crud.get_agent_actions(db, agent_id, action_type, equipment_id, limit)
        return {
            "total_actions": len(actions),
            "actions": [
                {"id": a.id, "agent_id": a.agent_id, "action_type": a.action_type,
                 "equipment_id": a.equipment_id, "action_data": a.action_data,
                 "confidence_score": a.confidence_score, "human_override": a.human_override,
                 "override_reason": a.override_reason, "timestamp": a.timestamp,
                 "execution_time": a.execution_time, "success": a.success,
                 "error_message": a.error_message}
                for a in actions
            ]
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving agent actions: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)