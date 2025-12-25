"""
Templates route for template management.
Created by UOIONHHC
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Template
from app.schemas import TemplateCreate, TemplateResponse, TemplateListItem
from app.services.template_service import TemplateService

router = APIRouter(prefix="/templates", tags=["templates"])

@router.post("", response_model=TemplateResponse)
def create_template(
    template_data: TemplateCreate,
    db: Session = Depends(get_db)
):
    """Create a new template."""
    service = TemplateService(db)
    template = service.create_template(template_data)
    
    # Convert to response format
    variables = [
        {
            "key": var.key,
            "label": var.label,
            "description": var.description,
            "example": var.example,
            "required": var.required,
            "dtype": var.dtype,
            "regex": var.regex,
            "enum_values": var.enum_values
        }
        for var in template.variables
    ]
    
    return TemplateResponse(
        id=template.id,
        title=template.title,
        file_description=template.file_description,
        jurisdiction=template.jurisdiction,
        doc_type=template.doc_type,
        body_md=template.body_md,
        similarity_tags=template.similarity_tags or [],
        variables=variables,
        created_at=template.created_at
    )

@router.get("", response_model=List[TemplateListItem])
def list_templates(
    doc_type: Optional[str] = Query(None),
    jurisdiction: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """List all templates with optional filters."""
    service = TemplateService(db)
    templates = service.list_templates(doc_type=doc_type, jurisdiction=jurisdiction, search=search)
    
    result = []
    for template in templates:
        result.append(TemplateListItem(
            id=template.id,
            title=template.title,
            doc_type=template.doc_type,
            jurisdiction=template.jurisdiction,
            variable_count=len(template.variables),
            created_at=template.created_at
        ))
    
    return result

@router.get("/{template_id}", response_model=TemplateResponse)
def get_template(
    template_id: str,
    db: Session = Depends(get_db)
):
    """Get template by ID with variables."""
    service = TemplateService(db)
    template = service.get_template(template_id)
    
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    
    variables = [
        {
            "key": var.key,
            "label": var.label,
            "description": var.description,
            "example": var.example,
            "required": var.required,
            "dtype": var.dtype,
            "regex": var.regex,
            "enum_values": var.enum_values
        }
        for var in template.variables
    ]
    
    return TemplateResponse(
        id=template.id,
        title=template.title,
        file_description=template.file_description,
        jurisdiction=template.jurisdiction,
        doc_type=template.doc_type,
        body_md=template.body_md,
        similarity_tags=template.similarity_tags or [],
        variables=variables,
        created_at=template.created_at
    )

@router.delete("/{template_id}")
def delete_template(
    template_id: str,
    db: Session = Depends(get_db)
):
    """Delete a template."""
    service = TemplateService(db)
    success = service.delete_template(template_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return {"message": "Template deleted successfully"}

