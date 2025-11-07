# Medical Diagnosis API

## Overview
A Flask-based REST API that uses DSPy with Google's Gemini AI to analyze patient symptoms and provide structured medical diagnoses in JSON format.

## Project Architecture

### Technology Stack
- **Backend Framework**: Flask (Python web framework)
- **AI Integration**: DSPy 3.0 with Gemini 2.5 Flash (via OpenAI-compatible endpoint)
- **Data Validation**: Pydantic for structured output validation
- **API Key Management**: Replit Secrets for secure GEMINI_API_KEY storage

### File Structure
```
/
├── app.py              # Main Flask application with API endpoints
├── .gitignore          # Python and Flask-specific ignore rules
├── pyproject.toml      # Python dependencies managed by uv
└── replit.md           # Project documentation
```

## Features

### API Endpoints

1. **GET /** - API Information
   - Returns service details and usage instructions

2. **GET /health** - Health Check
   - Returns service status

3. **POST /diagnose** - Medical Diagnosis
   - Input: JSON with patient symptoms
   - Output: Structured medical diagnosis including:
     - Condition name
     - Severity level (mild/moderate/severe)
     - Confidence level (low/medium/high)
     - Recommended actions
     - Potential causes
     - When to seek immediate care
     - Medical disclaimer

### DSPy Implementation
- Uses DSPy 3.0's native Pydantic integration with `dspy.Predict`
- ChatAdapter for reliable structured output generation
- Signature-based prompting with typed output fields
- Pydantic models ensure consistent JSON response format
- Gemini 2.5 Flash for fast, cost-effective AI responses

### Input Validation
- JSON payload validation
- Symptoms field requirement check
- Minimum symptom description length (10 characters)
- Type checking for string inputs

### Error Handling
- 400 errors for invalid input
- 500 errors for processing failures
- Descriptive error messages

## Environment Variables
- `GEMINI_API_KEY`: Google AI API key for Gemini model access

## Recent Changes
- 2025-11-07: Initial project setup with Flask, DSPy 3.0, and Gemini 2.5 Flash integration
- Configured DSPy with OpenAI-compatible Gemini endpoint for reliable API access
- Created medical diagnosis API with structured JSON output
- Implemented comprehensive input validation and error handling
- Added health check and API documentation endpoints

## Usage Example

```bash
curl -X POST http://localhost:5000/diagnose \
  -H "Content-Type: application/json" \
  -d '{"symptoms": "I have been experiencing persistent headaches for 3 days, along with sensitivity to light and nausea"}'
```

## Medical Disclaimer
This API provides AI-generated medical assessments and is NOT a substitute for professional medical advice, diagnosis, or treatment. Users should always consult qualified healthcare providers for medical concerns.
