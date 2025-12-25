"""
History route for draft instances.
Created by UOIONHHC
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Instance
from app.schemas import InstanceListItem, InstanceDetail
from app.services.draft_service import DraftService

router = APIRouter(prefix="/drafts", tags=["history"])

@router.get("/history", response_model=List[InstanceListItem])
def get_draft_history(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get draft generation history."""
    service = DraftService(db)
    instances = service.list_instances(limit=limit)
    
    result = []
    for instance in instances:
        # Get template title
        template_title = instance.template.title if instance.template else "Unknown"
        
        # Get preview (first 200 chars)
        preview = instance.draft_md[:200] + "..." if len(instance.draft_md) > 200 else instance.draft_md
        
        result.append(InstanceListItem(
            id=instance.id,
            template_id=instance.template_id,
            template_title=template_title,
            user_query=instance.user_query,
            created_at=instance.created_at,
            preview=preview
        ))
    
    return result

@router.get("/history/{instance_id}", response_model=InstanceDetail)
def get_draft_detail(
    instance_id: int,
    db: Session = Depends(get_db)
):
    """Get detailed draft instance."""
    service = DraftService(db)
    instance = service.get_instance(instance_id)
    
    if not instance:
        raise HTTPException(status_code=404, detail="Draft not found")
    
    template_title = instance.template.title if instance.template else "Unknown"
    
    return InstanceDetail(
        id=instance.id,
        template_id=instance.template_id,
        template_title=template_title,
        user_query=instance.user_query,
        answers_json=instance.answers_json,
        draft_md=instance.draft_md,
        status=instance.status,
        created_at=instance.created_at
    )

