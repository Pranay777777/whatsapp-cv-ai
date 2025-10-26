import google.generativeai as genai
import json
import re
from typing import Optional, Dict, Any
from app.config.settings import get_settings
from app.schemas.candidate import CandidateBase, EducationEntry
import logging

logger = logging.getLogger(__name__)

class AIParser:
    def __init__(self):
        settings = get_settings()
        try:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel('models/gemini-2.0-flash')
            logger.info("Gemini AI model initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Gemini AI: {e}")
            self.model = None
        
    def extract_candidate_info(self, text: str) -> Dict[str, Any]:
        """
        Extract candidate information from resume text using Gemini AI
        """
        if not self.model:
            return {
                "success": False,
                "data": None,
                "confidence": 0.0,
                "raw_response": None,
                "error": "AI model not initialized - check GEMINI_API_KEY"
            }
            
        try:
            prompt = self._build_extraction_prompt(text)
            response = self.model.generate_content(prompt)
            
            if not response.text:
                raise Exception("Empty response from AI model")
                
            # Parse JSON from response
            parsed_data = self._parse_ai_response(response.text)
            
            # Calculate confidence score
            confidence = self._calculate_confidence(parsed_data)
            
            return {
                "success": True,
                "data": parsed_data,
                "confidence": confidence,
                "raw_response": response.text,
                "error": None
            }
            
        except Exception as e:
            logger.error(f"AI parsing failed: {str(e)}")
            return {
                "success": False,
                "data": None,
                "confidence": 0.0,
                "raw_response": None,
                "error": str(e)
            }
    
    def _build_extraction_prompt(self, text: str) -> str:
        """Build the prompt for AI extraction"""
        return f"""
        Extract candidate information from the following resume text. Return ONLY a valid JSON object with the exact structure below. Do not include any other text or explanations.

        Resume Text:
        {text[:4000]}  # Limit text length

        Required JSON Schema:
        {{
            "full_name": "string or null",
            "email": "string or null", 
            "phone_number": "string or null",
            "skills": ["list", "of", "skills"],
            "experience_years": "number or null",
            "education": [
                {{
                    "degree": "string or null",
                    "institution": "string or null", 
                    "year": "string or null",
                    "field": "string or null"
                }}
            ],
            "current_company": "string or null",
            "current_position": "string or null", 
            "location": "string or null",
            "summary": "string or null"
        }}

        Instructions:
        - Extract only the information present in the text
        - For missing fields, use null
        - For skills, extract all technical and professional skills mentioned
        - For experience, calculate total years from all experiences
        - Keep education entries in chronological order
        - For summary, create a brief professional summary if not provided

        Return ONLY the JSON object:
        """
    
    def _parse_ai_response(self, response_text: str) -> Dict[str, Any]:
        """Parse AI response and extract JSON"""
        try:
            # Clean the response text to extract JSON
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                parsed_data = json.loads(json_str)
                
                # Ensure all required fields are present
                return self._ensure_schema_compliance(parsed_data)
            else:
                # Try to parse the entire response as JSON
                parsed_data = json.loads(response_text)
                return self._ensure_schema_compliance(parsed_data)
                
        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {e}")
            logger.debug(f"Raw AI response: {response_text}")
            # Return empty structure if parsing fails
            return self._get_empty_candidate_data()
        except Exception as e:
            logger.error(f"Unexpected error parsing AI response: {e}")
            return self._get_empty_candidate_data()
    
    def _ensure_schema_compliance(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Ensure the parsed data matches our expected schema"""
        expected_fields = [
            "full_name", "email", "phone_number", "skills", 
            "experience_years", "education", "current_company",
            "current_position", "location", "summary"
        ]
        
        # Ensure all fields are present
        for field in expected_fields:
            if field not in data:
                if field == "skills":
                    data[field] = []
                elif field == "education":
                    data[field] = []
                else:
                    data[field] = None
        
        # Ensure education entries have correct structure
        if data["education"]:
            for i, edu in enumerate(data["education"]):
                if not isinstance(edu, dict):
                    data["education"][i] = {"degree": None, "institution": None, "year": None, "field": None}
                else:
                    for edu_field in ["degree", "institution", "year", "field"]:
                        if edu_field not in edu:
                            edu[edu_field] = None
        
        return data
    
    def _calculate_confidence(self, data: Dict[str, Any]) -> float:
        """Calculate confidence score based on extracted data completeness"""
        required_fields = ['full_name', 'email', 'skills', 'experience_years']
        optional_fields = ['phone_number', 'current_company', 'education', 'current_position']
        
        total_fields = len(required_fields) + len(optional_fields)
        filled_count = 0
        
        # Check required fields
        for field in required_fields:
            if data.get(field):
                if field == 'skills' and isinstance(data[field], list) and len(data[field]) > 0:
                    filled_count += 2  # Weight skills heavily
                elif field != 'skills':
                    filled_count += 2  # Weight required fields higher
        
        # Check optional fields
        for field in optional_fields:
            if data.get(field):
                if field == 'education' and isinstance(data[field], list) and len(data[field]) > 0:
                    filled_count += 1
                elif field != 'education':
                    filled_count += 1
        
        max_score = (len(required_fields) * 2) + len(optional_fields)
        confidence = (filled_count / max_score) * 100 if max_score > 0 else 0
        
        return min(round(confidence, 1), 100.0)
    
    def _get_empty_candidate_data(self) -> Dict[str, Any]:
        """Return empty candidate data structure"""
        return {
            "full_name": None,
            "email": None,
            "phone_number": None,
            "skills": [],
            "experience_years": None,
            "education": [],
            "current_company": None,
            "current_position": None,
            "location": None,
            "summary": None
        }