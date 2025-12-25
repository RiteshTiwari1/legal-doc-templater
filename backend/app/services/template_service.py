"""
Template service for CRUD operations and matching.
Created by UOIONHHC
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, and_
from app.models import Template, TemplateVariable
from app.schemas import TemplateCreate, VariableDefinition
from app.services.gemini_service import GeminiService
from app.utils.text_processing import generate_template_id
import json

class TemplateService:
    """Service for template operations."""
    
    def __init__(self, db: Session):
        self.db = db
        self.gemini = GeminiService()
    
    def create_template(self, template_data: TemplateCreate) -> Template:
        """Create a new template with variables."""
        # Generate template ID if not provided
        template_id = generate_template_id(template_data.title)
        
        # Check if ID exists, append number if needed
        counter = 1
        original_id = template_id
        while self.db.query(Template).filter(Template.id == template_id).first():
            template_id = f"{original_id}_v{counter}"
            counter += 1
        
        # Create template
        template = Template(
            id=template_id,
            title=template_data.title,
            file_description=template_data.file_description,
            jurisdiction=template_data.jurisdiction,
            doc_type=template_data.doc_type,
            body_md=template_data.body_md,
            similarity_tags=template_data.similarity_tags or []
        )
        
        self.db.add(template)
        self.db.flush()  # Get template ID
        
        # Create variables
        for var_data in template_data.variables:
            variable = TemplateVariable(
                template_id=template.id,
                key=var_data.key,
                label=var_data.label,
                description=var_data.description,
                example=var_data.example,
                required=var_data.required,
                dtype=var_data.dtype,
                regex=var_data.regex,
                enum_values=var_data.enum_values
            )
            self.db.add(variable)
        
        self.db.commit()
        self.db.refresh(template)
        return template
    
    def get_template(self, template_id: str) -> Optional[Template]:
        """Get template by ID with variables."""
        return self.db.query(Template).filter(Template.id == template_id).first()
    
    def list_templates(
        self, 
        doc_type: Optional[str] = None,
        jurisdiction: Optional[str] = None,
        search: Optional[str] = None,
        limit: int = 100
    ) -> List[Template]:
        """List templates with optional filters."""
        query = self.db.query(Template)
        
        if doc_type:
            query = query.filter(Template.doc_type == doc_type)
        
        if jurisdiction:
            query = query.filter(Template.jurisdiction == jurisdiction)
        
        if search:
            query = query.filter(
                or_(
                    Template.title.ilike(f"%{search}%"),
                    Template.file_description.ilike(f"%{search}%")
                )
            )
        
        return query.limit(limit).all()
    
    def find_matching_templates(
        self, 
        user_query: str,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Find templates matching user query.
        
        Returns:
            List of template dictionaries with metadata
        """
        # Classify query
        classification = self.gemini.classify_query(user_query)
        
        # Build query
        query = self.db.query(Template)
        
        # Filter by doc_type if available
        if classification.get("doc_type") and classification["doc_type"] != "other":
            query = query.filter(Template.doc_type == classification["doc_type"])
        
        # Filter by jurisdiction if available
        if classification.get("jurisdiction"):
            query = query.filter(Template.jurisdiction == classification["jurisdiction"])
        
        # Get candidates
        candidates = query.limit(20).all()  # Get more candidates for scoring
        
        # Convert to dict format for Gemini scoring
        candidate_dicts = []
        for template in candidates:
            # Get preview (first 200 chars)
            preview = template.body_md[:200] + "..." if len(template.body_md) > 200 else template.body_md
            
            candidate_dicts.append({
                "id": template.id,
                "title": template.title,
                "doc_type": template.doc_type,
                "jurisdiction": template.jurisdiction,
                "similarity_tags": template.similarity_tags or [],
                "preview": preview
            })
        
        # Score with Gemini
        scored = self.gemini.match_template(user_query, candidate_dicts)
        
        # Return top matches
        return scored[:limit]
    
    def delete_template(self, template_id: str) -> bool:
        """Delete a template (cascades to variables)."""
        template = self.get_template(template_id)
        if template:
            self.db.delete(template)
            self.db.commit()
            return True
        return False

