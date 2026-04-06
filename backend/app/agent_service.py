from typing import Dict, Any, List, Optional
from langgraph.graph import StateGraph, START, END
from langchain_core.messages import HumanMessage
from typing_extensions import TypedDict
import json
from datetime import datetime

from backend.app.anomaly_detection import anomaly_detector
from backend.app.llm_service import llm_service
from backend.app.human_approval_service import human_approval_service, ApprovalType, ApprovalStatus
from backend.app.adaptive_learning_service import adaptive_learning_service
from backend.app import crud
from backend.app.database import get_db
import time

class MaintenanceAgentState(TypedDict):
    """State for the maintenance agent workflow"""
    sensor_data: Dict[str, Any]
    anomaly_detected: bool
    anomaly_details: Optional[Dict[str, Any]]
    maintenance_recommendation: Optional[Dict[str, Any]]
    ticket_created: bool
    alert_generated: bool
    human_approval_required: bool
    approval_request: Optional[Dict[str, Any]]
    workflow_complete: bool
    error_messages: List[str]

class MaintenanceAgent:
    """Agentic AI system for autonomous maintenance management"""
    
    def __init__(self):
        self.workflow = self._create_workflow()
    
    def _create_workflow(self) -> StateGraph:
        """Create the maintenance agent workflow using LangGraph"""
        
        # Create the state graph
        workflow = StateGraph(MaintenanceAgentState)
        
        # Add nodes
        workflow.add_node("analyze_sensor_data", self._analyze_sensor_data)
        workflow.add_node("detect_anomaly", self._detect_anomaly)
        workflow.add_node("generate_alert", self._generate_alert)
        workflow.add_node("assess_approval_requirement", self._assess_approval_requirement)
        workflow.add_node("create_maintenance_ticket", self._create_maintenance_ticket)
        workflow.add_node("complete_workflow", self._complete_workflow)
        
        # Add edges
        workflow.add_edge(START, "analyze_sensor_data")
        workflow.add_edge("analyze_sensor_data", "detect_anomaly")
        
        # Conditional edges based on anomaly detection
        workflow.add_conditional_edges(
            "detect_anomaly",
            self._route_after_anomaly_detection,
            {
                "anomaly_found": "generate_alert",
                "no_anomaly": "complete_workflow"
            }
        )
        
        workflow.add_edge("generate_alert", "assess_approval_requirement")
        
        # Conditional edges based on approval requirement
        workflow.add_conditional_edges(
            "assess_approval_requirement",
            self._route_after_approval_assessment,
            {
                "approval_required": "complete_workflow",  # Stop here, wait for human approval
                "no_approval_required": "create_maintenance_ticket"
            }
        )
        
        workflow.add_edge("create_maintenance_ticket", "complete_workflow")
        workflow.add_edge("complete_workflow", END)
        
        return workflow.compile()
    
    def _analyze_sensor_data(self, state: MaintenanceAgentState) -> MaintenanceAgentState:
        """Analyze incoming sensor data"""
        start_time = time.time()
        try:
            sensor_data = state["sensor_data"]
            
            # Log the data analysis
            print(f"🔍 Analyzing sensor data for {sensor_data.get('equipment_id', 'Unknown')}")
            
            # Store sensor data in database
            db = next(get_db())
            try:
                crud.create_sensor_data(
                    db=db,
                    equipment_id=sensor_data["equipment_id"],
                    equipment_type=sensor_data["equipment_type"],
                    sensor_type=sensor_data["sensor_type"],
                    value=sensor_data["value"],
                    unit=sensor_data["unit"],
                    location=sensor_data.get("location", "Unknown")
                )
                
                # Log agent action
                execution_time = time.time() - start_time
                crud.log_agent_action(
                    db=db,
                    agent_id="maintenance_agent",
                    action_type="SENSOR_DATA_ANALYSIS",
                    equipment_id=sensor_data["equipment_id"],
                    action_data=sensor_data,
                    confidence_score=0.9,  # High confidence for data analysis
                    execution_time=execution_time
                )
            finally:
                db.close()
            
            return state
            
        except Exception as e:
            state["error_messages"].append(f"Error analyzing sensor data: {str(e)}")
            return state
    
    def _detect_anomaly(self, state: MaintenanceAgentState) -> MaintenanceAgentState:
        """Detect anomalies in sensor data"""
        start_time = time.time()
        try:
            sensor_data = state["sensor_data"]
            
            # Get historical data for pattern analysis
            db = next(get_db())
            try:
                historical_data = crud.get_recent_sensor_data(
                    db=db,
                    equipment_id=sensor_data["equipment_id"],
                    hours=24
                )
                historical_values = [data.value for data in historical_data[-10:]]  # Last 10 readings
            finally:
                db.close()
            
            # Perform anomaly detection
            anomaly_result = anomaly_detector.detect_anomaly(
                sensor_type=sensor_data["sensor_type"],
                value=sensor_data["value"],
                equipment_type=sensor_data["equipment_type"],
                historical_data=historical_values
            )
            
            state["anomaly_detected"] = anomaly_result["is_anomaly"]
            
            # Log agent action
            execution_time = time.time() - start_time
            confidence_score = anomaly_result.get("confidence", 0.8)
            
            # Get a new database connection for logging
            db_log = next(get_db())
            try:
                crud.log_agent_action(
                    db=db_log,
                    agent_id="maintenance_agent",
                    action_type="ANOMALY_DETECTION",
                    equipment_id=sensor_data["equipment_id"],
                    action_data={
                        "anomaly_result": anomaly_result,
                        "sensor_data": sensor_data
                    },
                    confidence_score=confidence_score,
                    execution_time=execution_time,
                    success=True
                )
            finally:
                db_log.close()
            
            if anomaly_result["is_anomaly"]:
                # Get threshold value from settings based on sensor type
                threshold_value = 0.0
                sensor_type_lower = sensor_data["sensor_type"].lower()
                if sensor_type_lower == "vibration":
                    from config.settings import settings
                    threshold_value = settings.VIBRATION_THRESHOLD
                elif sensor_type_lower == "temperature":
                    from config.settings import settings
                    threshold_value = settings.TEMPERATURE_THRESHOLD
                elif sensor_type_lower == "pressure":
                    from config.settings import settings
                    threshold_value = settings.PRESSURE_THRESHOLD
                
                state["anomaly_details"] = {
                    **anomaly_result,
                    "equipment_id": sensor_data["equipment_id"],
                    "equipment_type": sensor_data["equipment_type"],
                    "sensor_type": sensor_data["sensor_type"],
                    "current_value": sensor_data["value"],
                    "threshold_value": threshold_value,
                    "timestamp": datetime.now().isoformat()
                }
                print(f"🚨 Anomaly detected: {anomaly_result['description']}")
            else:
                print(f"✅ Normal operation for {sensor_data['equipment_id']}")
            
            return state
            
        except Exception as e:
            state["error_messages"].append(f"Error detecting anomaly: {str(e)}")
            state["anomaly_detected"] = False
            return state
    
    def _generate_alert(self, state: MaintenanceAgentState) -> MaintenanceAgentState:
        """Generate anomaly alert and store in database"""
        try:
            anomaly_details = state["anomaly_details"]
            
            # Store alert in database
            db = next(get_db())
            try:
                alert = crud.create_anomaly_alert(
                    db=db,
                    equipment_id=anomaly_details["equipment_id"],
                    equipment_type=anomaly_details["equipment_type"],
                    sensor_type=anomaly_details["sensor_type"],
                    anomaly_type=anomaly_details["anomaly_type"],
                    severity=anomaly_details["severity"],
                    current_value=anomaly_details["current_value"],
                    threshold_value=anomaly_details.get("threshold_value", 0.0),
                    description=anomaly_details["description"]
                )
                
                state["anomaly_details"]["alert_id"] = alert.id
                state["alert_generated"] = True
                
                print(f"📢 Alert generated: ID {alert.id}")
                
            finally:
                db.close()
            
            return state
            
        except Exception as e:
            state["error_messages"].append(f"Error generating alert: {str(e)}")
            state["alert_generated"] = False
            return state
    
    def _assess_approval_requirement(self, state: MaintenanceAgentState) -> MaintenanceAgentState:
        """Assess whether human approval is required for the maintenance action"""
        start_time = time.time()
        try:
            anomaly_details = state["anomaly_details"]
            
            # Determine if approval is required based on severity and type
            approval_required = False
            approval_type = None
            urgency_level = anomaly_details["severity"]
            
            # Critical severity always requires approval
            if urgency_level == "CRITICAL":
                approval_required = True
                approval_type = ApprovalType.CRITICAL_MAINTENANCE
            
            # High severity with certain equipment types requires approval
            elif urgency_level == "HIGH":
                if anomaly_details["equipment_type"] in ["AGITATEUR_HEAD-STATION", "Pipeline_HEAD-STATION_TO_TERMINAL"]:
                    approval_required = True
                    approval_type = ApprovalType.CRITICAL_MAINTENANCE
                elif anomaly_details["sensor_type"] == "VIBRATION" and anomaly_details["current_value"] > 5.0:
                    approval_required = True
                    approval_type = ApprovalType.PARTS_REPLACEMENT
            
            # Medium severity with specific conditions
            elif urgency_level == "MEDIUM":
                if anomaly_details["equipment_type"] == "AGITATEUR_HEAD-STATION" and anomaly_details["sensor_type"] == "TEMPERATURE":
                    approval_required = True
                    approval_type = ApprovalType.PROCEDURE_CHANGE
            
            if approval_required and approval_type:
                # Generate AI recommendation for approval
                ai_recommendation = self._generate_approval_recommendation(anomaly_details)
                
                # Create approval request
                approval_request = human_approval_service.create_approval_request(
                    approval_type=approval_type,
                    equipment_id=anomaly_details["equipment_id"],
                    equipment_type=anomaly_details["equipment_type"],
                    title=f"Maintenance Approval Required - {anomaly_details['equipment_id']}",
                    description=anomaly_details["description"],
                    urgency_level=urgency_level,
                    estimated_impact=f"Potential {urgency_level.lower()} impact on {anomaly_details['equipment_type'].lower()} operation",
                    ai_recommendation=ai_recommendation,
                    ai_confidence=0.85  # High confidence for critical issues
                )
                
                state["human_approval_required"] = True
                state["approval_request"] = {
                    "id": approval_request.id,
                    "type": approval_request.approval_type.value,
                    "status": approval_request.status.value,
                    "expires_at": approval_request.expires_at.isoformat(),
                    "ai_recommendation": ai_recommendation
                }
                
                print(f"🔐 Human approval required: {approval_request.id}")
                
                # Register callback for when approval is processed
                human_approval_service.register_approval_callback(
                    approval_request.id,
                    self._on_approval_processed
                )
            else:
                state["human_approval_required"] = False
                state["approval_request"] = None
                print(f"✅ No human approval required for {anomaly_details['equipment_id']}")
            
            # Log agent action
            execution_time = time.time() - start_time
            db_log = next(get_db())
            try:
                crud.log_agent_action(
                    db=db_log,
                    agent_id="maintenance_agent",
                    action_type="APPROVAL_ASSESSMENT",
                    equipment_id=anomaly_details["equipment_id"],
                    action_data={
                        "approval_required": state["human_approval_required"],
                        "approval_request": state.get("approval_request"),
                        "anomaly_details": anomaly_details
                    },
                    confidence_score=0.85,
                    execution_time=execution_time,
                    success=True
                )
            finally:
                db_log.close()
            
            return state
            
        except Exception as e:
            state["error_messages"].append(f"Error assessing approval requirement: {str(e)}")
            state["human_approval_required"] = False
            return state
    
    def _generate_approval_recommendation(self, anomaly_details: Dict[str, Any]) -> str:
        """Generate AI recommendation for approval request"""
        try:
            if llm_service:
                prompt = f"""
                Generate a concise maintenance recommendation for approval:
                
                Equipment: {anomaly_details['equipment_id']} ({anomaly_details['equipment_type']})
                Issue: {anomaly_details['description']}
                Severity: {anomaly_details['severity']}
                Current Value: {anomaly_details['current_value']}
                Sensor Type: {anomaly_details['sensor_type']}
                
                Provide a brief recommendation including:
                1. Immediate action required
                2. Estimated downtime
                3. Safety considerations
                4. Cost implications
                
                Keep it under 200 words.
                """
                
                response = llm_service.generate_response(prompt)
                return response
            else:
                return f"Immediate maintenance required for {anomaly_details['equipment_id']} due to {anomaly_details['description']}. Estimated downtime: 2-4 hours."
                
        except Exception as e:
            return f"Maintenance approval required for {anomaly_details['equipment_id']}: {anomaly_details['description']}"
    
    def _on_approval_processed(self, request_id: str, approved: bool, approver: str, comments: Optional[str]):
        """Callback when human approval is processed"""
        try:
            if approved:
                print(f"✅ Approval {request_id} approved by {approver}")
                # Continue with maintenance ticket creation
                self._process_approved_maintenance(request_id)
            else:
                print(f"❌ Approval {request_id} rejected by {approver}: {comments}")
                # Log rejection and potentially adjust thresholds
                self._handle_rejected_approval(request_id, comments)
                
        except Exception as e:
            print(f"Error in approval callback: {str(e)}")
    
    def _process_approved_maintenance(self, request_id: str):
        """Process approved maintenance request"""
        try:
            # Get approval details
            db = next(get_db())
            try:
                approval_record = crud.get_approval_request(db, request_id)
                if approval_record:
                    # Create maintenance ticket for approved request
                    ticket = crud.create_maintenance_ticket(
                        db=db,
                        equipment_id=approval_record.equipment_id,
                        equipment_type=approval_record.equipment_type,
                        alert_id=0,  # Will be linked to original alert
                        ticket_type="CORRECTIVE",
                        priority=approval_record.urgency_level,
                        title=f"Approved: {approval_record.title}",
                        description=approval_record.description,
                        ai_recommendation=approval_record.ai_recommendation
                    )
                    print(f"🎫 Maintenance ticket created for approved request: {ticket.id}")
            finally:
                db.close()
                
        except Exception as e:
            print(f"Error processing approved maintenance: {str(e)}")
    
    def _handle_rejected_approval(self, request_id: str, rejection_reason: Optional[str]):
        """Handle rejected approval"""
        try:
            print(f"📝 Logging rejected approval {request_id}: {rejection_reason}")
            # Could implement logic to adjust thresholds or create alternative recommendations
            # For now, just log the rejection
            
        except Exception as e:
            print(f"Error handling rejected approval: {str(e)}")
    
    def _create_maintenance_ticket(self, state: MaintenanceAgentState) -> MaintenanceAgentState:
        """Create maintenance ticket with AI recommendations"""
        try:
            anomaly_details = state["anomaly_details"]
            
            # Generate AI recommendations
            if llm_service:
                recommendation = llm_service.generate_maintenance_recommendation(anomaly_details)
                maintenance_report = llm_service.generate_maintenance_report(
                    anomaly_details, 
                    {
                        "equipment_id": anomaly_details["equipment_id"],
                        "equipment_type": anomaly_details["equipment_type"],
                        "location": "Head station"
                    }
                )
            else:
                recommendation = {
                    "priority": anomaly_details["severity"],
                    "action_type": "CORRECTIVE",
                    "estimated_duration": "2-4 hours",
                    "step_by_step_actions": ["Inspect equipment", "Take corrective action"]
                }
                maintenance_report = f"Maintenance required for {anomaly_details['equipment_id']} due to {anomaly_details['description']}"
            
            # Create maintenance ticket
            db = next(get_db())
            try:
                ticket = crud.create_maintenance_ticket(
                    db=db,
                    equipment_id=anomaly_details["equipment_id"],
                    equipment_type=anomaly_details["equipment_type"],
                    alert_id=anomaly_details.get("alert_id", 0),
                    ticket_type=recommendation.get("action_type", "CORRECTIVE"),
                    priority=recommendation.get("priority", anomaly_details["severity"]),
                    title=f"{anomaly_details['sensor_type'].title()} Anomaly - {anomaly_details['equipment_id']}",
                    description=anomaly_details["description"],
                    ai_recommendation=maintenance_report
                )
                
                state["maintenance_recommendation"] = {
                    "ticket_id": ticket.id,
                    "priority": ticket.priority,
                    "recommendation": recommendation,
                    "report": maintenance_report
                }
                state["ticket_created"] = True
                
                print(f"🎫 Maintenance ticket created: ID {ticket.id}")
                
            finally:
                db.close()
            
            return state
            
        except Exception as e:
            state["error_messages"].append(f"Error creating maintenance ticket: {str(e)}")
            state["ticket_created"] = False
            return state
    
    def _complete_workflow(self, state: MaintenanceAgentState) -> MaintenanceAgentState:
        """Complete the workflow"""
        state["workflow_complete"] = True
        
        if state["anomaly_detected"]:
            print(f"✅ Maintenance workflow completed successfully for anomaly")
        else:
            print(f"✅ Monitoring workflow completed - no anomalies detected")
        
        return state
    
    def _route_after_anomaly_detection(self, state: MaintenanceAgentState) -> str:
        """Route workflow based on anomaly detection result"""
        if state["anomaly_detected"]:
            return "anomaly_found"
        else:
            return "no_anomaly"
    
    def _route_after_approval_assessment(self, state: MaintenanceAgentState) -> str:
        """Route workflow based on approval requirement assessment"""
        if state["human_approval_required"]:
            return "approval_required"
        else:
            return "no_approval_required"
    
    def process_sensor_data(self, sensor_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process sensor data through the maintenance workflow"""
        
        # Initialize workflow state
        initial_state = MaintenanceAgentState(
            sensor_data=sensor_data,
            anomaly_detected=False,
            anomaly_details=None,
            maintenance_recommendation=None,
            ticket_created=False,
            alert_generated=False,
            human_approval_required=False,
            approval_request=None,
            workflow_complete=False,
            error_messages=[]
        )
        
        # Execute workflow
        try:
            final_state = self.workflow.invoke(initial_state)
            
            return {
                "status": "success",
                "anomaly_detected": final_state["anomaly_detected"],
                "anomaly_details": final_state.get("anomaly_details"),
                "maintenance_recommendation": final_state.get("maintenance_recommendation"),
                "ticket_created": final_state["ticket_created"],
                "alert_generated": final_state["alert_generated"],
                "error_messages": final_state["error_messages"]
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "anomaly_detected": False,
                "ticket_created": False,
                "alert_generated": False
            }

# Initialize global maintenance agent
maintenance_agent = MaintenanceAgent()
