#!/usr/bin/env python3
"""
Generate 2 test records with delays for AI learning system
"""

import sys
import os
import time
import random
from datetime import datetime, timedelta

# Add the project root to the Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from backend.app.database import get_db
from backend.app import crud, models

def generate_test_data():
    """Generate 2 test records with delays"""
    print("🔄 Generating 2 test records with delays...")
    
    db = next(get_db())
    try:
        # Generate first record
        print("📝 Generating record 1...")
        action1 = models.AgentActionLog(
            agent_id="maintenance_agent",
            action_type="ANOMALY_DETECTION",
            equipment_id="10-AG-001",
            action_data=str({"test": "data", "record": 1}),
            confidence_score=0.85,
            human_override=False,
            timestamp=datetime.now() - timedelta(hours=2),
            execution_time=0.5,
            success=True
        )
        db.add(action1)
        db.commit()
        print("✅ Record 1 created")
        
        # Wait 2 seconds
        print("⏳ Waiting 2 seconds...")
        time.sleep(2)
        
        # Generate second record
        print("📝 Generating record 2...")
        action2 = models.AgentActionLog(
            agent_id="maintenance_agent",
            action_type="ALERT_GENERATION",
            equipment_id="10-PU-002",
            action_data=str({"test": "data", "record": 2}),
            confidence_score=0.92,
            human_override=True,
            override_reason="Test override",
            timestamp=datetime.now() - timedelta(hours=1),
            execution_time=0.8,
            success=True
        )
        db.add(action2)
        db.commit()
        print("✅ Record 2 created")
        
        # Wait 2 seconds
        print("⏳ Waiting 2 seconds...")
        time.sleep(2)
        
        # Generate feedback for the actions
        print("📝 Generating feedback...")
        feedback1 = models.LearningFeedback(
            agent_action_id=action1.id,
            feedback_type="APPROVAL",
            feedback_data=str({"comment": "Good detection", "record": 1}),
            provided_by="test_user",
            impact_score=0.8
        )
        db.add(feedback1)
        
        feedback2 = models.LearningFeedback(
            agent_action_id=action2.id,
            feedback_type="REJECTION",
            feedback_data=str({"comment": "Needs improvement", "record": 2}),
            provided_by="test_user",
            impact_score=0.9
        )
        db.add(feedback2)
        
        db.commit()
        print("✅ Feedback created")
        
        print("🎉 Test data generation complete!")
        print("📊 You should now see non-zero metrics in the AI Learning Analytics dashboard")
        
    except Exception as e:
        print(f"❌ Error generating test data: {str(e)}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    generate_test_data() 