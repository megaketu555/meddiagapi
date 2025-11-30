import os
import io
import base64
import logging
import tempfile
from flask import Flask, request, jsonify
import dspy
from pydantic import BaseModel, Field, field_validator
from typing import List, Optional
from PIL import Image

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


class NutritionalInfo(BaseModel):
    food_name: str = Field(description="Name of the identified food item")
    serving_size: str = Field(description="Estimated serving size (e.g., '1 cup', '100g', '1 medium')")
    calories: int = Field(description="Estimated calories per serving")
    protein_grams: float = Field(description="Estimated protein in grams")
    carbohydrates_grams: float = Field(description="Estimated carbohydrates in grams")
    fat_grams: float = Field(description="Estimated fat in grams")
    fiber_grams: float = Field(description="Estimated dietary fiber in grams")
    sugar_grams: float = Field(description="Estimated sugar in grams")
    sodium_mg: float = Field(description="Estimated sodium in milligrams")
    key_vitamins: List[str] = Field(description="Key vitamins present in significant amounts")
    key_minerals: List[str] = Field(description="Key minerals present in significant amounts")
    health_benefits: List[str] = Field(description="Notable health benefits of this food")
    dietary_considerations: List[str] = Field(description="Dietary considerations or warnings (allergies, high sodium, etc.)")
    confidence: str = Field(description="Confidence level in the analysis: low, medium, or high")
    disclaimer: str = Field(default="Nutritional values are AI-estimated and may vary. For precise information, consult food labels or a registered dietitian.")
    
    @field_validator('confidence')
    @classmethod
    def validate_confidence(cls, v: str) -> str:
        v_lower = v.lower()
        if v_lower in ['low', 'medium', 'high']:
            return v_lower.capitalize()
        logger.warning(f"Unexpected confidence value: {v}, normalizing to 'Medium'")
        return 'Medium'


class FoodAnalysisSignature(dspy.Signature):
    """Analyze a food image and provide detailed nutritional information."""
    
    image: dspy.Image = dspy.InputField(desc="Image of the food item to analyze")
    food_name: str = dspy.OutputField(desc="Name of the identified food item")
    serving_size: str = dspy.OutputField(desc="Estimated serving size")
    calories: int = dspy.OutputField(desc="Estimated calories per serving")
    protein_grams: float = dspy.OutputField(desc="Estimated protein in grams")
    carbohydrates_grams: float = dspy.OutputField(desc="Estimated carbohydrates in grams")
    fat_grams: float = dspy.OutputField(desc="Estimated fat in grams")
    fiber_grams: float = dspy.OutputField(desc="Estimated dietary fiber in grams")
    sugar_grams: float = dspy.OutputField(desc="Estimated sugar in grams")
    sodium_mg: float = dspy.OutputField(desc="Estimated sodium in milligrams")
    key_vitamins: List[str] = dspy.OutputField(desc="Key vitamins present")
    key_minerals: List[str] = dspy.OutputField(desc="Key minerals present")
    health_benefits: List[str] = dspy.OutputField(desc="Notable health benefits")
    dietary_considerations: List[str] = dspy.OutputField(desc="Dietary considerations or warnings")
    confidence: str = dspy.OutputField(desc="Confidence level: low, medium, or high")


class FoodAnalysisModule(dspy.Module):
    def __init__(self):
        super().__init__()
        self.analyze = dspy.Predict(FoodAnalysisSignature)
    
    def forward(self, image: dspy.Image):
        result = self.analyze(image=image)
        
        nutrition = NutritionalInfo(
            food_name=result.food_name,
            serving_size=result.serving_size,
            calories=result.calories,
            protein_grams=result.protein_grams,
            carbohydrates_grams=result.carbohydrates_grams,
            fat_grams=result.fat_grams,
            fiber_grams=result.fiber_grams,
            sugar_grams=result.sugar_grams,
            sodium_mg=result.sodium_mg,
            key_vitamins=result.key_vitamins,
            key_minerals=result.key_minerals,
            health_benefits=result.health_benefits,
            dietary_considerations=result.dietary_considerations,
            confidence=result.confidence
        )
        return nutrition


food_analysis_module = FoodAnalysisModule()


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy", "service": "Medical Diagnosis API"}), 200


@app.route('/diagnose', methods=['POST'])
def diagnose():
    try:
        data = request.get_json(silent=True)
        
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


@app.route('/analyze-food', methods=['POST'])
def analyze_food():
    try:
        img: Optional[Image.Image] = None
        
        if 'image' in request.files:
            file = request.files['image']
            if file.filename == '':
                logger.warning("Empty filename received")
                return jsonify({"error": "No image selected"}), 400
            
            try:
                img = Image.open(file.stream)
            except Exception as e:
                logger.warning(f"Invalid image file: {str(e)}")
                return jsonify({"error": "Invalid image file"}), 400
        
        elif request.is_json:
            data = request.get_json()
            if 'image_base64' not in data:
                logger.warning("Request received with no image data")
                return jsonify({"error": "No image provided. Send image as file upload or base64 in JSON"}), 400
            
            try:
                image_data = base64.b64decode(data['image_base64'])
                img = Image.open(io.BytesIO(image_data))
            except Exception as e:
                logger.warning(f"Invalid base64 image data: {str(e)}")
                return jsonify({"error": "Invalid base64 image data"}), 400
        
        else:
            logger.warning("Request received with no image")
            return jsonify({"error": "No image provided. Send image as 'image' field in multipart form or as 'image_base64' in JSON"}), 400
        
        if img is None:
            return jsonify({"error": "Failed to process image"}), 400
        
        if img.mode == 'RGBA':
            img = img.convert('RGB')
        
        with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as tmp_file:
            img.save(tmp_file, format='JPEG')
            tmp_path = tmp_file.name
        
        try:
            logger.info(f"Processing food image analysis...")
            
            dspy_image = dspy.Image.from_file(tmp_path)
            
            nutrition_result = food_analysis_module.forward(image=dspy_image)
            
            logger.info(f"Food analysis completed: {nutrition_result.food_name} ({nutrition_result.calories} calories)")
            
            response = {
                "status": "success",
                "nutrition": nutrition_result.model_dump()
            }
            
            return jsonify(response), 200
            
        finally:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
    
    except Exception as e:
        logger.error(f"Error processing food analysis request: {str(e)}", exc_info=True)
        return jsonify({
            "status": "error",
            "error": str(e),
            "message": "An error occurred while processing your request"
        }), 500


@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "service": "Medical & Nutrition Analysis API",
        "version": "1.1.0",
        "endpoints": {
            "GET /": "API information",
            "GET /health": "Health check endpoint",
            "POST /diagnose": "Diagnose patient symptoms",
            "POST /analyze-food": "Analyze food image for nutritional value"
        },
        "usage": {
            "diagnose": {
                "endpoint": "/diagnose",
                "method": "POST",
                "content_type": "application/json",
                "body": {
                    "symptoms": "Description of patient symptoms"
                },
                "example": {
                    "symptoms": "I have been experiencing persistent headaches for 3 days, along with sensitivity to light and nausea"
                }
            },
            "analyze_food": {
                "endpoint": "/analyze-food",
                "method": "POST",
                "content_type": "multipart/form-data OR application/json",
                "options": [
                    "Upload image file as 'image' field in multipart form",
                    "Send base64-encoded image as 'image_base64' in JSON body"
                ],
                "example_curl": "curl -X POST -F 'image=@food.jpg' http://localhost:5000/analyze-food"
            }
        }
    }), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
