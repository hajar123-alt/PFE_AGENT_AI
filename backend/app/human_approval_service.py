from typing import Dict, Any, List, Optional, Callable
from enum import Enum
from datetime import datetime, timedelta
import uuid
import json
from dataclasses import dataclass
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app import crud, models

class ApprovalStatus(Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
    AUTO_APPROVED = "AUTO_APPROVED"

class ApprovalType(Enum):
    CRITICAL_MAINTENANCE = "CRITICAL_MAINTENANCE"
    EQUIPMENT_SHUTDOWN = "EQUIPMENT_SHUTDOWN"
    PARTS_REPLACEMENT = "PARTS_REPLACEMENT"
    PROCEDURE_CHANGE = "PROCEDURE_CHANGE"
    THRESHOLD_ADJUSTMENT = "THRESHOLD_ADJUSTMENT"

@dataclass
class ApprovalRequest:
    id: str
    approval_type: ApprovalType
    equipment_id: str
    equipment_type: str
    title: str
    description: str
    urgency_level: str
    estimated_impact: str
    ai_recommendation: str
    created_at: datetime
    expires_at: datetime
    status: ApprovalStatus
    requested_by: str = "AI_AGENT"
    approved_by: Optional[str] = None
    approved_at: Optional[datetime] = None
    rejection_reason: Optional[str] = None
    auto_approval_threshold: Optional[float] = None

class HumanApprovalService:
    """Service for managing human-in-the-loop approval workflows"""
    
    def __init__(self):
        self.auto_approval_rules = {
            ApprovalType.CRITICAL_MAINTENANCE: {
                "severity_threshold": 0.8,  # Auto-approve if confidence > 80%
                "time_window": timedelta(hours=2),  # Auto-approve after 2 hours if no response
                "max_auto_approval_severity": "HIGH"  # Don't auto-approve CRITICAL
            },
            ApprovalType.EQUIPMENT_SHUTDOWN: {
                "severity_threshold": 0.9,
                "time_window": timedelta(hours=1),
                "max_auto_approval_severity": "MEDIUM"
            },
            ApprovalType.PARTS_REPLACEMENT: {
                "severity_threshold": 0.7,
                "time_window": timedelta(hours=4),
                "max_auto_approval_severity": "HIGH"
            }
        }
        
        self.approval_callbacks: Dict[str, Callable] = {}
    
    def create_approval_request(
        self,
        approval_type: ApprovalType,
        equipment_id: str,
        equipment_type: str,
        title: str,
        description: str,
        urgency_level: str,
        estimated_impact: str,
        ai_recommendation: str,
        ai_confidence: float = 0.0,
        auto_approval_threshold: Optional[float] = None
    ) -> ApprovalRequest:
        """Create a new approval request"""
        
        request_id = str(uuid.uuid4())
        created_at = datetime.now()
        
        # Set expiration time based on urgency
        urgency_windows = {
            "CRITICAL": timedelta(hours=10),
            "HIGH": timedelta(hours=2),
            "MEDIUM": timedelta(hours=6),
            "LOW": timedelta(hours=24)
        }
        expires_at = created_at + urgency_windows.get(urgency_level, timedelta(hours=2))
        
        # Check if auto-approval should be applied
        status = ApprovalStatus.PENDING
        if auto_approval_threshold and ai_confidence >= auto_approval_threshold:
            status = ApprovalStatus.AUTO_APPROVED
            approved_at = created_at
            approved_by = "AI_AUTO_APPROVAL"
        else:
            approved_at = None
            approved_by = None
        
        approval_request = ApprovalRequest(
            id=request_id,
            approval_type=approval_type,
            equipment_id=equipment_id,
            equipment_type=equipment_type,
            title=title,
            description=description,
            urgency_level=urgency_level,
            estimated_impact=estimated_impact,
            ai_recommendation=ai_recommendation,
            created_at=created_at,
            expires_at=expires_at,
            status=status,
            approved_by=approved_by,
            approved_at=approved_at,
            auto_approval_threshold=auto_approval_threshold
        )
        
        # Store in database
        self._store_approval_request(approval_request)
        
        # Register callback for when approval is processed
        self.approval_callbacks[request_id] = self._default_approval_callback
        
        return approval_request
    
    def process_approval(
        self,
        request_id: str,
        approved: bool,
        approver: str,
        comments: Optional[str] = None
    ) -> bool:
        """Process human approval decision"""
        
        db = next(get_db())
        try:
            # Get approval request from database
            approval_record = crud.get_approval_request(db, request_id)
            if not approval_record:
                raise ValueError(f"Approval request {request_id} not found")
            
            if approval_record.status != "PENDING":
                raise ValueError(f"Approval request {request_id} is not pending")
            
            # Update status
            new_status = ApprovalStatus.APPROVED if approved else ApprovalStatus.REJECTED
            crud.update_approval_status(
                db,
                request_id,
                new_status.value,
                approver,
                comments
            )
            
            # Execute callback
            if request_id in self.approval_callbacks:
                self.approval_callbacks[request_id](request_id, approved, approver, comments)
            
            return True
            
        except Exception as e:
            print(f"Error processing approval: {str(e)}")
            return False
        finally:
            db.close()
    
    def check_expired_approvals(self) -> List[ApprovalRequest]:
        """Check for expired approval requests and apply auto-approval rules"""
        expired_requests = []
        
        db = next(get_db())
        try:
            pending_requests = crud.get_pending_approval_requests(db)
            
            for request in pending_requests:
                if datetime.now() > request.expires_at:
                    # Check auto-approval rules
                    auto_approved = self._apply_auto_approval_rules(request)
                    
                    if auto_approved:
                        crud.update_approval_status(
                            db,
                            request.id,
                            ApprovalStatus.AUTO_APPROVED.value,
                            "AI_AUTO_APPROVAL",
                            "Auto-approved due to expiration and confidence threshold"
                        )
                    else:
                        crud.update_approval_status(
                            db,
                            request.id,
                            ApprovalStatus.EXPIRED.value,
                            "SYSTEM",
                            "Request expired without approval"
                        )
                    
                    expired_requests.append(request)
            
            return expired_requests
            
        finally:
            db.close()
    
    def _apply_auto_approval_rules(self, request) -> bool:
        """Apply auto-approval rules based on type and confidence"""
        rules = self.auto_approval_rules.get(request.approval_type)
        if not rules:
            return False
        
        # Check if within time window
        time_elapsed = datetime.now() - request.created_at
        if time_elapsed < rules["time_window"]:
            return False
        
        # Check severity threshold
        if request.urgency_level == "CRITICAL" and rules["max_auto_approval_severity"] != "CRITICAL":
            return False
        
        # Check AI confidence if available
        if hasattr(request, 'ai_confidence') and request.ai_confidence:
            return request.ai_confidence >= rules["severity_threshold"]
        
        return True
    
    def _store_approval_request(self, approval_request: ApprovalRequest):
        """Store approval request in database"""
        db = next(get_db())
        try:
            crud.create_approval_request(
                db=db,
                request_id=approval_request.id,
                approval_type=approval_request.approval_type.value,
                equipment_id=approval_request.equipment_id,
                equipment_type=approval_request.equipment_type,
                title=approval_request.title,
                description=approval_request.description,
                urgency_level=approval_request.urgency_level,
                estimated_impact=approval_request.estimated_impact,
                ai_recommendation=approval_request.ai_recommendation,
                status=approval_request.status.value,
                created_at=approval_request.created_at,
                expires_at=approval_request.expires_at,
                approved_by=approval_request.approved_by,
                approved_at=approval_request.approved_at
            )
        finally:
            db.close()
    
    def _default_approval_callback(self, request_id: str, approved: bool, approver: str, comments: Optional[str]):
        """Default callback for approval processing"""
        print(f"Approval {request_id} {'approved' if approved else 'rejected'} by {approver}")
        if comments:
            print(f"Comments: {comments}")
    
    def register_approval_callback(self, request_id: str, callback: Callable):
        """Register a custom callback for approval processing"""
        self.approval_callbacks[request_id] = callback
    
    def get_pending_approvals(self, equipment_id: Optional[str] = None) -> List[ApprovalRequest]:
        """Get pending approval requests"""
        db = next(get_db())
        try:
            requests = crud.get_pending_approval_requests(db, equipment_id)
            return [
                ApprovalRequest(
                    id=req.id,
                    approval_type=ApprovalType(req.approval_type),
                    equipment_id=req.equipment_id,
                    equipment_type=req.equipment_type,
                    title=req.title,
                    description=req.description,
                    urgency_level=req.urgency_level,
                    estimated_impact=req.estimated_impact,
                    ai_recommendation=req.ai_recommendation,
                    created_at=req.created_at,
                    expires_at=req.expires_at,
                    status=ApprovalStatus(req.status),
                    requested_by=req.requested_by,
                    approved_by=req.approved_by,
                    approved_at=req.approved_at,
                    rejection_reason=req.rejection_reason
                ) for req in requests
            ]
        finally:
            db.close()

# Global instance
human_approval_service = HumanApprovalService() 