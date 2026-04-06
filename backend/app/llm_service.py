import openai
from typing import Dict, List, Optional
from config.settings import settings
import json
import time

class LLMService:
    def __init__(self):
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
        
        self.client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = "gpt-4o"
    
    def generate_maintenance_report(self, anomaly_data: Dict, equipment_data: Dict) -> str:
        """Generate AI-powered maintenance report"""
        
        prompt = f"""
        As an expert maintenance engineer for OCP equipment, analyze the following anomaly data and generate a comprehensive maintenance report.

        Equipment Details:
        - Equipment ID: {equipment_data.get('equipment_id', 'N/A')}
        - Equipment Type: {equipment_data.get('equipment_type', 'N/A')}
        - Location: {equipment_data.get('location', 'N/A')}

        Anomaly Information:
        - Sensor Type: {anomaly_data.get('sensor_type', 'N/A')}
        - Current Value: {anomaly_data.get('current_value', 'N/A')}
        - Threshold: {anomaly_data.get('threshold_value', 'N/A')}
        - Severity: {anomaly_data.get('severity', 'N/A')}
        - Description: {anomaly_data.get('description', 'N/A')}

        Please provide:
        1. Root Cause Analysis
        2. Immediate Actions Required
        3. Recommended Maintenance Schedule
        4. Risk Assessment
        5. Cost Implications

        Keep the report professional, concise, and actionable.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert maintenance engineer specializing in OCP equipment."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=1000,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return f"Error generating maintenance report: {str(e)}"
    
    def generate_maintenance_recommendation(self, anomaly_data: Dict) -> Dict:
        """Generate specific maintenance recommendations"""
        
        prompt = f"""
        Based on the following equipment anomaly, provide specific maintenance recommendations:

        Anomaly Details:
        - Equipment: {anomaly_data.get('equipment_type', 'N/A')}
        - Sensor: {anomaly_data.get('sensor_type', 'N/A')}
        - Current Value: {anomaly_data.get('current_value', 'N/A')}
        - Severity: {anomaly_data.get('severity', 'N/A')}

        Provide response in the following JSON format:
        {{
            "priority": "LOW/MEDIUM/HIGH/CRITICAL",
            "action_type": "PREVENTIVE/CORRECTIVE/EMERGENCY",
            "estimated_duration": "duration in hours",
            "required_skills": ["skill1", "skill2"],
            "tools_required": ["tool1", "tool2"],
            "safety_precautions": ["precaution1", "precaution2"],
            "step_by_step_actions": ["step1", "step2", "step3"]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert maintenance planner. Always respond with valid JSON."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.2
            )
            
            content = response.choices[0].message.content.strip()
            
            # Try to parse JSON response
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                # Fallback if JSON parsing fails
                return {
                    "priority": "MEDIUM",
                    "action_type": "CORRECTIVE",
                    "estimated_duration": "2-4 hours",
                    "required_skills": ["Mechanical maintenance"],
                    "tools_required": ["Standard tools"],
                    "safety_precautions": ["Follow safety protocols"],
                    "step_by_step_actions": [content]
                }
        
        except Exception as e:
            return {
                "priority": "MEDIUM",
                "action_type": "CORRECTIVE",
                "estimated_duration": "Unknown",
                "required_skills": ["Technical expertise"],
                "tools_required": ["Standard maintenance tools"],
                "safety_precautions": ["Follow all safety protocols"],
                "step_by_step_actions": [f"Error generating recommendations: {str(e)}"]
            }
    
    def chat_response(self, user_message: str, context: Dict = None) -> str:
        """Generate chatbot response with context"""
        
        system_prompt = """You are an AI assistant for an OCP maintenance system. 
        You help engineers and operators understand equipment status, anomalies, and maintenance requirements.
        
        You have access to:
        - Real-time equipment sensor data
        - Anomaly alerts and their analysis
        - Maintenance recommendations
        - Historical performance data
        
        Provide helpful, accurate, and professional responses. If you don't have specific information, 
        clearly state the limitations and suggest how to obtain the needed information."""
        
        # Add context information if provided
        if context:
            context_text = f"\n\nCurrent System Context:\n{json.dumps(context, indent=2)}"
            system_prompt += context_text
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=500,
                temperature=0.4
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return f"I apologize, but I'm experiencing technical difficulties. Error: {str(e)}"
    
    def explain_anomaly(self, anomaly_data: Dict) -> str:
        """Provide detailed explanation of detected anomaly"""
        
        prompt = f"""
        Explain the following equipment anomaly in simple terms that both technical and non-technical staff can understand:

        Equipment: {anomaly_data.get('equipment_type', 'N/A')}
        Sensor: {anomaly_data.get('sensor_type', 'N/A')}
        Current Reading: {anomaly_data.get('current_value', 'N/A')}
        Normal Range: Up to {anomaly_data.get('threshold_value', 'N/A')}
        Severity: {anomaly_data.get('severity', 'N/A')}

        Please explain:
        1. What this sensor measures and why it's important
        2. What the current reading means
        3. Potential causes of this anomaly
        4. What could happen if not addressed
        5. Next steps recommended

        Keep the explanation clear and avoid overly technical jargon.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are a technical expert who excels at explaining complex concepts in simple terms."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=600,
                temperature=0.3
            )
            
            return response.choices[0].message.content.strip()
        
        except Exception as e:
            return f"Unable to provide explanation due to technical error: {str(e)}"

# Initialize global LLM service
llm_service = LLMService() if settings.OPENAI_API_KEY else None
