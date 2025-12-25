"""
Gemini API service for LLM operations.
Created by UOIONHHC
"""
import json
import os
import google.generativeai as genai
from typing import List, Dict, Any, Optional
from app.config import settings
from app.schemas import VariableDefinition

# Configure Gemini
genai.configure(api_key=settings.GEMINI_API_KEY)

class GeminiService:
    """Service for interacting with Gemini API."""
    
    def __init__(self):
        # Get model name from config, try multiple working models
        model_name = os.getenv("GEMINI_MODEL", None)
        
        # List of models to try in order (based on availability test)
        model_candidates = []
        if model_name:
            if not model_name.startswith("models/"):
                model_candidates.append(f"models/{model_name}")
            else:
                model_candidates.append(model_name)
        
        # Add known working models (tested: gemini-2.5-flash works)
        model_candidates.extend([
            "models/gemini-2.5-flash",   # Fast and capable (CONFIRMED WORKING)
            "models/gemini-2.0-flash-001",  # Stable flash
            "models/gemini-1.5-pro",     # Pro version
            "models/gemini-1.5-flash",   # Flash version
            "models/gemini-pro-latest",  # Latest stable (may have quota issues)
        ])
        
        # Try each model
        self.model = None
        for candidate in model_candidates:
            try:
                self.model = genai.GenerativeModel(candidate)
                print(f"Successfully initialized Gemini model: {candidate}")
                break
            except Exception as e:
                print(f"Failed to initialize {candidate}: {str(e)[:100]}")
                continue
        
        if self.model is None:
            raise ValueError(
                f"Failed to initialize any Gemini model. "
                f"Tried: {model_candidates}. "
                f"Please check your GEMINI_API_KEY is valid."
            )
    
    def extract_variables(
        self, 
        document_text: str, 
        existing_variables: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Extract variables from document text.
        
        Args:
            document_text: Text content of the document
            existing_variables: List of already extracted variables (for chunking)
        
        Returns:
            Dictionary with 'variables' and 'similarity_tags'
        """
        if existing_variables:
            prompt = f"""You are a legal document templating assistant. Extract ONLY NEW variables from this document chunk.

EXISTING VARIABLES (do not duplicate these):
{json.dumps(existing_variables, indent=2)}

Extract only variables that are NOT already in the existing list. If the same concept appears, reuse the existing key name.

Return JSON only with this structure:
{{
  "variables": [
    {{
      "key": "variable_name_snake_case",
      "label": "Human Readable Label",
      "description": "What this variable represents",
      "example": "Example value",
      "required": true,
      "dtype": "string|date|number|currency"
    }}
  ],
  "similarity_tags": ["tag1", "tag2"]
}}

Document chunk:
{document_text[:50000]}  # Limit chunk size
"""
        else:
            prompt = f"""You are a legal document templating assistant. Analyze this legal document and identify reusable fields that should become variables.

Rules:
- Identify fields like: names, dates, amounts, policy numbers, addresses, case numbers, etc.
- Use domain-generic names (not document-specific)
- Use snake_case for keys
- Do NOT variable-ize mandatory statutory text, only party-specific facts
- Deduplicate logically identical fields

Return JSON only with this structure:
{{
  "variables": [
    {{
      "key": "variable_name_snake_case",
      "label": "Human Readable Label",
      "description": "What this variable represents",
      "example": "Example value from document",
      "required": true,
      "dtype": "string|date|number|currency"
    }}
  ],
  "similarity_tags": ["insurance", "notice", "india"]
}}

Document:
{document_text[:50000]}  # Limit chunk size
"""
        
        try:
            # Add generation config for better reliability
            generation_config = {
                "temperature": 0.1,  # Lower temperature for more consistent output
                "top_p": 0.95,
                "top_k": 40,
            }
            
            response = self.model.generate_content(
                prompt,
                generation_config=generation_config
            )
            text = response.text.strip()
            
            # Extract JSON from response (might have markdown code blocks)
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            result = json.loads(text)
            return result
        except json.JSONDecodeError as e:
            # Try to extract JSON even if parsing fails
            print(f"JSON decode error. Response text: {text[:500]}")
            raise ValueError(f"Error parsing Gemini response as JSON: {str(e)}")
        except Exception as e:
            raise ValueError(f"Error extracting variables: {str(e)}")
    
    def classify_query(self, user_query: str) -> Dict[str, Any]:
        """
        Classify user query to understand intent.
        
        Returns:
            Dictionary with doc_type, jurisdiction, keywords, intent
        """
        prompt = f"""Analyze this user request for drafting a legal document and classify it.

User request: "{user_query}"

Return JSON only:
{{
  "doc_type": "legal_notice|contract|agreement|petition|other",
  "jurisdiction": "IN|US|UK|other or null",
  "keywords": ["keyword1", "keyword2"],
  "intent": "brief description"
}}

Document type examples: legal_notice, contract, agreement, petition, affidavit, etc.
Jurisdiction: country code (IN, US, UK) or null if not specified.
"""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            return json.loads(text)
        except Exception as e:
            # Fallback if classification fails
            return {
                "doc_type": "other",
                "jurisdiction": None,
                "keywords": user_query.lower().split(),
                "intent": user_query
            }
    
    def match_template(self, user_query: str, template_candidates: List[Dict]) -> List[Dict]:
        """
        Score template candidates against user query.
        
        Returns:
            List of templates with scores, sorted by relevance
        """
        if not template_candidates:
            return []
        
        candidates_str = json.dumps(template_candidates, indent=2)
        
        prompt = f"""Given this user request and candidate templates, score each template for relevance (0.0 to 1.0).

User request: "{user_query}"

Candidate templates:
{candidates_str}

Return JSON array with scores:
[
  {{
    "template_id": "tpl_123",
    "score": 0.95,
    "justification": "Why this matches"
  }}
]

Sort by score descending.
"""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            scored = json.loads(text)
            
            # Merge scores back into candidates
            score_map = {item["template_id"]: item for item in scored}
            for candidate in template_candidates:
                if candidate["id"] in score_map:
                    candidate["score"] = score_map[candidate["id"]]["score"]
                    candidate["justification"] = score_map[candidate["id"]]["justification"]
                else:
                    candidate["score"] = 0.0
                    candidate["justification"] = "No match found"
            
            # Sort by score
            template_candidates.sort(key=lambda x: x.get("score", 0.0), reverse=True)
            return template_candidates
        except Exception as e:
            # Fallback: return candidates with default scores
            for candidate in template_candidates:
                candidate["score"] = 0.5
                candidate["justification"] = "Could not score"
            return template_candidates
    
    def prefill_variables(self, user_query: str, variables: List[Dict]) -> Dict[str, Any]:
        """
        Extract variable values from user query.
        
        Returns:
            Dictionary of pre-filled variables
        """
        variables_str = json.dumps([{"key": v["key"], "label": v["label"], "dtype": v.get("dtype"), "example": v.get("example", "")} for v in variables], indent=2)
        
        prompt = f"""You are extracting values from a user query to pre-fill template variables.

User query: "{user_query}"

Template variables needed:
{variables_str}

INSTRUCTIONS:
- Look for values in the user query that match each variable
- For dates: Look for dates in formats like "2025-01-20", "January 20, 2025", "20/01/2025"
- For names: Look for person names (e.g., "John Doe", "Jane Smith")
- For policy numbers: Look for alphanumeric codes (e.g., "POL-123", "123456")
- For amounts: Look for numbers with currency indicators (e.g., "50000", "INR 50000")
- Match variable keys to extracted values
- Only return variables where you found a clear match

Return JSON with only the variables that have values found in the query:
{{
  "variable_key": "extracted_value",
  "another_key": "another_value"
}}

Examples:
- Query: "Draft notice for John Doe on 2025-01-20"
  Variables: [{{"key": "claimant_name", "label": "Claimant name"}}, {{"key": "incident_date", "label": "Incident date"}}]
  Return: {{"claimant_name": "John Doe", "incident_date": "2025-01-20"}}

- Query: "Create document with policy POL-123"
  Variables: [{{"key": "policy_number", "label": "Policy number"}}]
  Return: {{"policy_number": "POL-123"}}

If no values found, return empty object {{}}.
"""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            return json.loads(text)
        except Exception as e:
            return {}
    
    def generate_questions(self, variables: List[Dict]) -> List[Dict]:
        """
        Generate human-friendly questions for missing variables.
        
        Returns:
            List of question objects
        """
        variables_str = json.dumps(variables, indent=2)
        
        prompt = f"""Convert these variable definitions into polite, clear, human-friendly questions.

Variables:
{variables_str}

Rules:
- NO variable names in questions (don't say "policy_number", say "insurance policy number")
- Include format hints
- Be natural and polite
- Include examples if available

Return JSON array:
[
  {{
    "variable_key": "policy_number",
    "question": "What is the insurance policy number exactly as it appears on the policy schedule?",
    "example": "302786965",
    "required": true
  }}
]
"""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            
            return json.loads(text)
        except Exception as e:
            # Fallback: generate simple questions
            questions = []
            for var in variables:
                questions.append({
                    "variable_key": var["key"],
                    "question": f"What is the {var['label'].lower()}?",
                    "example": var.get("example", ""),
                    "required": var.get("required", True)
                })
            return questions
    
    def create_template_body(self, original_text: str, variables: List[Dict]) -> str:
        """
        Create template body by replacing variable values with {{variable}} placeholders.
        
        This is a simplified version - in production, you might want Gemini to identify
        exact spans to replace for better accuracy.
        """
        template_body = original_text
        
        # For each variable, try to find and replace its example value
        for var in variables:
            example = var.get("example", "")
            if example:
                # Simple replacement (can be improved)
                key = var["key"]
                # Convert example to string (it might be int, float, etc.)
                example_str = str(example)
                if example_str:
                    # Replace example value with {{key}}
                    template_body = template_body.replace(example_str, f"{{{{{key}}}}}")
        
        return template_body

