"""
Draft generation service.
Created by UOIONHHC
"""
from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.models import Template, TemplateVariable, Instance
from app.services.gemini_service import GeminiService
from app.services.template_service import TemplateService
import json

class DraftService:
    """Service for draft generation."""
    
    def __init__(self, db: Session):
        self.db = db
        self.gemini = GeminiService()
        self.template_service = TemplateService(db)
    
    def find_matching_templates(self, user_query: str) -> List[Dict[str, Any]]:
        """Find templates matching user query."""
        return self.template_service.find_matching_templates(user_query, limit=5)
    
    def get_questions_for_template(
        self, 
        template_id: str, 
        user_query: str
    ) -> Dict[str, Any]:
        """
        Get questions for missing variables in template.
        
        Returns:
            Dictionary with 'prefilled' and 'questions'
        """
        template = self.template_service.get_template(template_id)
        if not template:
            raise ValueError(f"Template {template_id} not found")
        
        # Get all variables
        variables = [
            {
                "key": var.key,
                "label": var.label,
                "description": var.description,
                "example": var.example,
                "required": var.required,
                "dtype": var.dtype
            }
            for var in template.variables
        ]
        
        # Pre-fill variables from query
        prefilled = self.gemini.prefill_variables(user_query, variables)
        
        # Find missing required variables
        required_vars = [v for v in variables if v["required"]]
        missing_vars = [v for v in required_vars if v["key"] not in prefilled]
        
        # Also include optional vars that weren't prefilled
        optional_vars = [v for v in variables if not v["required"] and v["key"] not in prefilled]
        missing_vars.extend(optional_vars)
        
        # Generate questions
        questions = self.gemini.generate_questions(missing_vars)
        
        return {
            "prefilled": prefilled,
            "questions": questions
        }
    
    def generate_draft(
        self, 
        template_id: str, 
        user_query: str, 
        answers: Dict[str, Any]
    ) -> Instance:
        """
        Generate final draft from template and answers.
        
        Args:
            template_id: Template to use
            user_query: Original user request
            answers: Dictionary of variable values
        
        Returns:
            Instance with generated draft
        """
        template = self.template_service.get_template(template_id)
        if not template:
            raise ValueError(f"Template {template_id} not found")
        
        # Render draft by replacing {{variables}} with values
        draft_md = template.body_md
        for key, value in answers.items():
            placeholder = f"{{{{{key}}}}}"
            draft_md = draft_md.replace(placeholder, str(value))
        
        # Create instance
        instance = Instance(
            template_id=template_id,
            user_query=user_query,
            answers_json=answers,
            draft_md=draft_md,
            status="completed"
        )
        
        self.db.add(instance)
        self.db.commit()
        self.db.refresh(instance)
        
        return instance
    
    def get_instance(self, instance_id: int) -> Instance:
        """Get draft instance by ID."""
        return self.db.query(Instance).filter(Instance.id == instance_id).first()
    
    def list_instances(self, limit: int = 50) -> List[Instance]:
        """List all draft instances."""
        return self.db.query(Instance).order_by(Instance.created_at.desc()).limit(limit).all()

