from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import json
import numpy as np
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app import crud, models

class AdaptiveLearningService:
    """Service for adaptive learning from human feedback and agent performance"""
    
    def __init__(self):
        self.learning_rate = 0.1
        self.confidence_thresholds = {
            "anomaly_detection": 0.8,
            "maintenance_recommendation": 0.7,
            "approval_assessment": 0.85
        }
        self.performance_metrics = {}
    
    def analyze_agent_performance(self, agent_id: str, time_window: int = 24) -> Dict[str, Any]:
        """Analyze agent performance over time window"""
        db = next(get_db())
        try:
            # Get agent actions in time window
            cutoff_time = datetime.now() - timedelta(hours=time_window)
            actions = db.query(models.AgentActionLog).filter(
                models.AgentActionLog.agent_id == agent_id,
                models.AgentActionLog.timestamp >= cutoff_time
            ).all()
            
            if not actions:
                return {"error": "No actions found for analysis"}
            
            # Calculate performance metrics
            total_actions = len(actions)
            successful_actions = len([a for a in actions if a.success])
            human_overrides = len([a for a in actions if a.human_override])
            
            # Calculate confidence scores
            confidence_scores = [a.confidence_score for a in actions if a.confidence_score is not None]
            avg_confidence = np.mean(confidence_scores) if confidence_scores else 0.0
            
            # Calculate execution times
            execution_times = [a.execution_time for a in actions if a.execution_time is not None]
            avg_execution_time = np.mean(execution_times) if execution_times else 0.0
            
            # Get feedback data
            feedback_data = self._get_feedback_for_actions([a.id for a in actions])
            
            performance_metrics = {
                "total_actions": total_actions,
                "success_rate": successful_actions / total_actions if total_actions > 0 else 0.0,
                "human_override_rate": human_overrides / total_actions if total_actions > 0 else 0.0,
                "average_confidence": avg_confidence,
                "average_execution_time": avg_execution_time,
                "feedback_count": len(feedback_data),
                "positive_feedback_rate": self._calculate_positive_feedback_rate(feedback_data),
                "time_window_hours": time_window
            }
            
            # Store performance metrics
            self.performance_metrics[agent_id] = performance_metrics
            
            return performance_metrics
            
        finally:
            db.close()
    
    def adjust_thresholds_based_on_feedback(self, agent_id: str) -> Dict[str, float]:
        """Adjust confidence thresholds based on human feedback"""
        db = next(get_db())
        try:
            # Get recent feedback
            recent_feedback = crud.get_learning_feedback(db, limit=100)
            
            if not recent_feedback:
                return self.confidence_thresholds
            
            # Analyze feedback patterns
            feedback_by_type = {}
            for feedback in recent_feedback:
                feedback_type = feedback.feedback_type
                if feedback_type not in feedback_by_type:
                    feedback_by_type[feedback_type] = []
                feedback_by_type[feedback_type].append(feedback)
            
            # Adjust thresholds based on feedback
            adjusted_thresholds = self.confidence_thresholds.copy()
            
            for action_type, current_threshold in adjusted_thresholds.items():
                if action_type in feedback_by_type:
                    feedback_list = feedback_by_type[action_type]
                    positive_rate = self._calculate_positive_feedback_rate(feedback_list)
                    
                    # Adjust threshold based on feedback
                    if positive_rate < 0.7:  # Low positive feedback
                        # Increase threshold (be more conservative)
                        adjusted_thresholds[action_type] = min(0.95, current_threshold + 0.05)
                    elif positive_rate > 0.9:  # High positive feedback
                        # Decrease threshold (be more aggressive)
                        adjusted_thresholds[action_type] = max(0.5, current_threshold - 0.03)
            
            # Update stored thresholds
            self.confidence_thresholds = adjusted_thresholds
            
            return adjusted_thresholds
            
        finally:
            db.close()
    
    def generate_learning_recommendations(self, agent_id: str) -> List[Dict[str, Any]]:
        """Generate recommendations for agent improvement"""
        recommendations = []
        
        # Get performance metrics
        performance = self.performance_metrics.get(agent_id, {})
        
        if not performance:
            return [{"type": "info", "message": "No performance data available for recommendations"}]
        
        # Analyze success rate
        success_rate = performance.get("success_rate", 0.0)
        if success_rate < 0.8:
            recommendations.append({
                "type": "warning",
                "category": "success_rate",
                "message": f"Low success rate ({success_rate:.2%}). Consider reviewing anomaly detection thresholds.",
                "suggestion": "Increase confidence thresholds or improve training data quality."
            })
        
        # Analyze human override rate
        override_rate = performance.get("human_override_rate", 0.0)
        if override_rate > 0.3:
            recommendations.append({
                "type": "warning",
                "category": "human_overrides",
                "message": f"High human override rate ({override_rate:.2%}). Agent decisions frequently overridden.",
                "suggestion": "Review decision logic and gather more feedback for learning."
            })
        
        # Analyze confidence scores
        avg_confidence = performance.get("average_confidence", 0.0)
        if avg_confidence < 0.6:
            recommendations.append({
                "type": "info",
                "category": "confidence",
                "message": f"Low average confidence ({avg_confidence:.2%}). Agent uncertain about decisions.",
                "suggestion": "Improve training data or adjust model parameters."
            })
        
        # Analyze execution time
        avg_execution_time = performance.get("average_execution_time", 0.0)
        if avg_execution_time > 5.0:  # More than 5 seconds
            recommendations.append({
                "type": "warning",
                "category": "performance",
                "message": f"Slow execution time ({avg_execution_time:.2f}s). Performance optimization needed.",
                "suggestion": "Optimize algorithms or increase computational resources."
            })
        
        # Check for positive feedback
        positive_feedback_rate = performance.get("positive_feedback_rate", 0.0)
        if positive_feedback_rate < 0.7:
            recommendations.append({
                "type": "warning",
                "category": "feedback",
                "message": f"Low positive feedback rate ({positive_feedback_rate:.2%}). Human users not satisfied.",
                "suggestion": "Review recent decisions and gather more specific feedback."
            })
        
        return recommendations
    
    def learn_from_feedback(self, agent_action_id: int, feedback_type: str, 
                           feedback_data: Dict[str, Any], impact_score: float = 1.0):
        """Learn from human feedback and update agent behavior"""
        db = next(get_db())
        try:
            # Save feedback
            crud.save_learning_feedback(
                db=db,
                agent_action_id=agent_action_id,
                feedback_type=feedback_type,
                feedback_data=feedback_data,
                provided_by=feedback_data.get("provided_by", "unknown"),
                impact_score=impact_score
            )
            
            # Update learning based on feedback type
            if feedback_type == "APPROVAL":
                self._learn_from_approval_feedback(feedback_data, impact_score)
            elif feedback_type == "REJECTION":
                self._learn_from_rejection_feedback(feedback_data, impact_score)
            elif feedback_type == "CORRECTION":
                self._learn_from_correction_feedback(feedback_data, impact_score)
            elif feedback_type == "ENHANCEMENT":
                self._learn_from_enhancement_feedback(feedback_data, impact_score)
            
            print(f"📚 Learning from {feedback_type} feedback for action {agent_action_id}")
            
        finally:
            db.close()
    
    def _learn_from_approval_feedback(self, feedback_data: Dict[str, Any], impact_score: float):
        """Learn from approval feedback"""
        # Positive reinforcement - maintain or slightly decrease thresholds
        action_type = feedback_data.get("action_type", "general")
        if action_type in self.confidence_thresholds:
            current_threshold = self.confidence_thresholds[action_type]
            # Slightly decrease threshold for approved actions
            self.confidence_thresholds[action_type] = max(0.5, current_threshold - 0.02 * impact_score)
    
    def _learn_from_rejection_feedback(self, feedback_data: Dict[str, Any], impact_score: float):
        """Learn from rejection feedback"""
        # Negative reinforcement - increase thresholds
        action_type = feedback_data.get("action_type", "general")
        if action_type in self.confidence_thresholds:
            current_threshold = self.confidence_thresholds[action_type]
            # Increase threshold for rejected actions
            self.confidence_thresholds[action_type] = min(0.95, current_threshold + 0.05 * impact_score)
    
    def _learn_from_correction_feedback(self, feedback_data: Dict[str, Any], impact_score: float):
        """Learn from correction feedback"""
        # Learn specific corrections
        correction_type = feedback_data.get("correction_type", "general")
        if correction_type == "threshold_adjustment":
            # Adjust specific thresholds based on correction
            new_threshold = feedback_data.get("suggested_threshold")
            action_type = feedback_data.get("action_type")
            if new_threshold and action_type in self.confidence_thresholds:
                self.confidence_thresholds[action_type] = new_threshold
    
    def _learn_from_enhancement_feedback(self, feedback_data: Dict[str, Any], impact_score: float):
        """Learn from enhancement feedback"""
        # Learn new patterns or improvements
        enhancement_type = feedback_data.get("enhancement_type", "general")
        if enhancement_type == "new_pattern":
            # Could implement pattern learning here
            pass
    
    def _get_feedback_for_actions(self, action_ids: List[int]) -> List[models.LearningFeedback]:
        """Get feedback for specific agent actions"""
        db = next(get_db())
        try:
            feedback = []
            for action_id in action_ids:
                action_feedback = crud.get_learning_feedback(db, agent_action_id=action_id)
                feedback.extend(action_feedback)
            return feedback
        finally:
            db.close()
    
    def _calculate_positive_feedback_rate(self, feedback_list: List[models.LearningFeedback]) -> float:
        """Calculate positive feedback rate"""
        if not feedback_list:
            return 0.0
        
        positive_count = 0
        for feedback in feedback_list:
            if feedback.feedback_type in ["APPROVAL", "ENHANCEMENT"]:
                positive_count += 1
        
        return positive_count / len(feedback_list)
    
    def get_learning_summary(self) -> Dict[str, Any]:
        """Get summary of learning progress"""
        return {
            "confidence_thresholds": self.confidence_thresholds,
            "learning_rate": self.learning_rate,
            "performance_metrics": self.performance_metrics,
            "total_agents_tracked": len(self.performance_metrics)
        }

# Global instance
adaptive_learning_service = AdaptiveLearningService() 