# Medical & Nutrition Analysis API

A Flask-based REST API that uses DSPy with Google's Gemini AI to:
1. Analyze patient symptoms and provide structured medical diagnoses
2. Analyze food images for nutritional information

## Features

- 🤖 **AI-Powered Diagnosis**: Uses Google's Gemini 2.5 Flash via DSPy 3.0
- 🍎 **Food Image Analysis**: Multimodal AI to analyze food photos for nutritional value
- 📊 **Structured Output**: Returns JSON with detailed information
- ✅ **Input Validation**: Comprehensive error handling and data validation
- 🔒 **Secure**: API key management through environment variables
- 📝 **Logging**: Full request/response logging for debugging

## Installation

1. Clone the repository:
```bash
git clone https://github.com/YOUR_USERNAME/medical-diagnosis-api.git
cd medical-diagnosis-api
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up your Gemini API key:
```bash
export GEMINI_API_KEY="your-api-key-here"
```

Get a free API key from [Google AI Studio](https://aistudio.google.com/apikey).

## Usage

1. Start the server:
```bash
python app.py
```

2. The API will run on `http://localhost:5000`

3. Test with curl:
```bash
curl -X POST http://localhost:5000/diagnose \
  -H "Content-Type: application/json" \
  -d '{"symptoms": "I have been experiencing persistent headaches for 3 days, along with sensitivity to light and nausea"}'
```

## API Endpoints

### GET /
Returns API information and usage instructions

### GET /health
Health check endpoint

### POST /diagnose
Analyzes patient symptoms and returns diagnosis

**Request Body:**
```json
{
  "symptoms": "Description of patient symptoms (minimum 10 characters)"
}
```

**Response:**
```json
{
  "status": "success",
  "input": {
    "symptoms": "..."
  },
  "diagnosis": {
    "condition_name": "Migraine",
    "severity": "Moderate",
    "confidence": "High",
    "recommended_actions": [...],
    "potential_causes": [...],
    "when_to_seek_immediate_care": "...",
    "disclaimer": "..."
  }
}
```

### POST /analyze-food
Analyzes a food image for nutritional information

**Option 1 - File Upload (multipart/form-data):**
```bash
curl -X POST -F "image=@food.jpg" http://localhost:5000/analyze-food
```

**Option 2 - Base64 (JSON):**
```json
{
  "image_base64": "BASE64_ENCODED_IMAGE_DATA"
}
```

**Response:**
```json
{
  "status": "success",
  "nutrition": {
    "food_name": "Apple",
    "serving_size": "1 medium apple (approx. 182g)",
    "calories": 95,
    "protein_grams": 0.5,
    "carbohydrates_grams": 25.0,
    "fat_grams": 0.3,
    "fiber_grams": 4.4,
    "sugar_grams": 19.0,
    "sodium_mg": 2.0,
    "key_vitamins": ["Vitamin C", "Vitamin K", "Vitamin B6"],
    "key_minerals": ["Potassium", "Copper", "Manganese"],
    "health_benefits": [...],
    "dietary_considerations": [...],
    "confidence": "High",
    "disclaimer": "..."
  }
}
```

## Technology Stack

- **Backend**: Flask (Python web framework)
- **AI**: DSPy 3.0 with Gemini 2.5 Flash
- **Validation**: Pydantic for structured output
- **Language**: Python 3.11+

## Project Structure

```
medical-diagnosis-api/
├── app.py              # Main Flask application
├── .gitignore          # Git ignore rules
├── pyproject.toml      # Python dependencies
├── requirements.txt    # Pip dependencies
├── README.md           # This file
└── replit.md          # Project documentation
```

## Disclaimers

### Medical Disclaimer

⚠️ **Important**: This API provides AI-generated medical assessments and is NOT a substitute for professional medical advice, diagnosis, or treatment. Users should always consult qualified healthcare providers for medical concerns.

### Nutritional Disclaimer
⚠️ **Important**: Nutritional values are AI-estimated based on visual analysis and may vary significantly. For precise nutritional information, consult food labels or a registered dietitian.

## License

MIT License - feel free to use this project for your own purposes.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
