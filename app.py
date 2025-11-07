import os
import logging
from flask import Flask, request, jsonify
import dspy
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

gemini_api_key = os.getenv('GEMINI_API_KEY')
if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set")

lm = dspy.LM(
    'openai/gemini-2.5-flash',
    api_key=gemini_api_key,
    api_base='https://generativelanguage.googleapis.com/v1beta/openai/'
)
dspy.configure(lm=lm, adapter=dspy.ChatAdapter())


class MedicalDiagnosis(BaseModel):
    condition_name: str = Field(description="The primary medical condition identified")
    severity: str = Field(description="Severity level: mild, moderate, or severe")
    confidence: str = Field(description="Confidence level: low, medium, or high")
    recommended_actions: List[str] = Field(description="List of recommended actions for the patient")
    potential_causes: List[str] = Field(description="List of potential underlying causes")
    when_to_seek_immediate_care: str = Field(description="Conditions under which immediate medical attention is needed")
    disclaimer: str = Field(default="This is an AI-generated assessment and not a substitute for professional medical advice. Please consult a healthcare provider for proper diagnosis and treatment.")
    
    @field_validator('severity')
    @classmethod
    def validate_severity(cls, v: str) -> str:
        v_lower = v.lower()
        if v_lower in ['mild', 'moderate', 'severe']:
            return v_lower.capitalize()
        logger.warning(f"Unexpected severity value: {v}, normalizing to 'Moderate'")
        return 'Moderate'
    
    @field_validator('confidence')
    @classmethod
    def validate_confidence(cls, v: str) -> str:
        v_lower = v.lower()
        if v_lower in ['low', 'medium', 'high']:
            return v_lower.capitalize()
        logger.warning(f"Unexpected confidence value: {v}, normalizing to 'Medium'")
        return 'Medium'


class DiagnosisSignature(dspy.Signature):
    """Analyze patient symptoms and provide a structured medical diagnosis."""
    
    symptoms: str = dspy.InputField(desc="Patient's reported symptoms")
    condition_name: str = dspy.OutputField(desc="The primary medical condition identified")
    severity: str = dspy.OutputField(desc="Severity level: mild, moderate, or severe")
    confidence: str = dspy.OutputField(desc="Confidence level: low, medium, or high")
    recommended_actions: List[str] = dspy.OutputField(desc="List of recommended actions for the patient")
    potential_causes: List[str] = dspy.OutputField(desc="List of potential underlying causes")
    when_to_seek_immediate_care: str = dspy.OutputField(desc="Conditions under which immediate medical attention is needed")


class MedicalDiagnosisModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.diagnose = dspy.Predict(DiagnosisSignature)
    
    def forward(self, symptoms: str):
        result = self.diagnose(symptoms=symptoms)
        
        diagnosis = MedicalDiagnosis(
            condition_name=result.condition_name,
            severity=result.severity,
            confidence=result.confidence,
            recommended_actions=result.recommended_actions,
            potential_causes=result.potential_causes,
            when_to_seek_immediate_care=result.when_to_seek_immediate_care
        )
        return diagnosis


diagnosis_module = MedicalDiagnosisModule()


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "Medical Diagnosis API"}), 200


@app.route('/diagnose', methods=['POST'])
def diagnose():
    try:
        data = request.get_json()
        
        if not data:
            logger.warning("Request received with no JSON data")
            return jsonify({"error": "No JSON data provided"}), 400
        
        symptoms = data.get('symptoms')
        
        if not symptoms:
            logger.warning("Request received with missing 'symptoms' field")
            return jsonify({"error": "Missing required field: 'symptoms'"}), 400
        
        if not isinstance(symptoms, str):
            logger.warning(f"Invalid symptoms type: {type(symptoms)}")
            return jsonify({"error": "'symptoms' must be a string"}), 400
        
        if len(symptoms.strip()) < 10:
            logger.warning(f"Symptoms too short: {len(symptoms.strip())} characters")
            return jsonify({"error": "Please provide more detailed symptoms (at least 10 characters)"}), 400
        
        logger.info(f"Processing diagnosis request for symptoms: {symptoms[:50]}...")
        
        diagnosis_result = diagnosis_module.forward(symptoms=symptoms)
        
        logger.info(f"Diagnosis completed: {diagnosis_result.condition_name} (severity: {diagnosis_result.severity}, confidence: {diagnosis_result.confidence})")
        
        response = {
            "status": "success",
            "input": {
                "symptoms": symptoms
            },
            "diagnosis": diagnosis_result.model_dump()
        }
        
        return jsonify(response), 200
    
    except Exception as e:
        logger.error(f"Error processing diagnosis request: {str(e)}", exc_info=True)
        return jsonify({
            "status": "error",
            "error": str(e),
            "message": "An error occurred while processing your request"
        }), 500


@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "service": "Medical Diagnosis API",
        "version": "1.0.0",
        "endpoints": {
            "GET /": "API information",
            "GET /health": "Health check endpoint",
            "POST /diagnose": "Diagnose patient symptoms"
        },
        "usage": {
            "endpoint": "/diagnose",
            "method": "POST",
            "body": {
                "symptoms": "Description of patient symptoms"
            },
            "example": {
                "symptoms": "I have been experiencing persistent headaches for 3 days, along with sensitivity to light and nausea"
            }
        }
    }), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
