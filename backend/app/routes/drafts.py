"""
Drafts route for draft generation.
Created by UOIONHHC
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas import (
    DraftMatchRequest, DraftMatchResponse, TemplateMatch, WebSearchResult,
    DraftGenerateRequest, DraftResponse, QuestionsResponse
)
from app.services.draft_service import DraftService

router = APIRouter(prefix="/drafts", tags=["drafts"])

@router.post("/match", response_model=DraftMatchResponse)
def match_templates(
    request: DraftMatchRequest,
    db: Session = Depends(get_db)
):
    """Find matching templates for user query."""
    service = DraftService(db)
    matches = service.find_matching_templates(request.query)

    # Check if we should trigger exa.ai web search (bonus feature)
    # Trigger when: no matches OR all matches have score < 0.6 (60%)
    should_search_web = (
        not matches or
        all(m.get("score", 0) < 0.6 for m in matches)
    )

    web_results = []
    if should_search_web:
        try:
            from app.services.exa_service import ExaService
            exa = ExaService()
            # Try to find similar documents on web
            web_docs = exa.search_similar_documents(request.query, num_results=3)
            if web_docs:
                web_results = [
                    WebSearchResult(
                        url=doc["url"],
                        title=doc["title"],
                        snippet=doc["snippet"],
                        score=doc["score"]
                    )
                    for doc in web_docs
                ]
        except (ValueError, ImportError) as e:
            # Exa.ai not configured or error - continue normally
            print(f"Exa.ai search failed: {str(e)}")
            pass

        if web_results:
            # Return web results (exa.ai triggered!)
            return DraftMatchResponse(matches=[], alternatives=[], web_results=web_results)
        elif not matches:
            # No local matches and no web results
            return DraftMatchResponse(matches=[], alternatives=[], web_results=[])
    
    # Format matches
    formatted_matches = []
    for match in matches:
        formatted_matches.append(TemplateMatch(
            template_id=match["id"],
            title=match["title"],
            score=match.get("score", 0.0),
            justification=match.get("justification", "Match found"),
            preview=match.get("preview", "")
        ))
    
    # Top match and alternatives
    top_match = formatted_matches[0] if formatted_matches else None
    alternatives = formatted_matches[1:4] if len(formatted_matches) > 1 else []
    
    return DraftMatchResponse(
        matches=[top_match] if top_match else [],
        alternatives=alternatives,
        web_results=[]  # No web results if templates found
    )

@router.post("/process-web-document")
def process_web_document(
    url: str = Query(..., description="URL of document to process"),
    user_query: str = Query(..., description="Original user query"),
    db: Session = Depends(get_db)
):
    """
    Process a web document: Download → Parse → Extract → Create Template.
    Bonus feature endpoint.
    """
    try:
        from app.services.exa_service import ExaService
        from app.services.document_parser import DocumentParser
        from app.services.gemini_service import GeminiService
        from app.services.template_service import TemplateService
        
        exa = ExaService()
        parser = DocumentParser()
        gemini = GeminiService()
        template_service = TemplateService(db)
        
        # Process the web document
        result = exa.process_web_document(
            url=url,
            document_parser=parser,
            gemini_service=gemini,
            text_processor=None,  # Functions imported inside method
            db_session=db,
            template_service=template_service
        )
        
        if not result:
            raise HTTPException(status_code=500, detail="Failed to process web document. The document may be inaccessible or in an unsupported format.")
        
        # Return template match format so frontend can use it
        return {
            "template_id": result["template_id"],
            "title": result["title"],
            "url": url,
            "variables_count": result["variables_count"],
            "message": "Template created successfully from web document"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error processing web document: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Error processing web document: {str(e)}")

@router.post("/questions", response_model=QuestionsResponse)
def get_questions(
    request: DraftMatchRequest,
    template_id: str = Query(..., description="Template ID"),
    db: Session = Depends(get_db)
):
    """Get questions for missing variables in template."""
    service = DraftService(db)
    
    try:
        result = service.get_questions_for_template(template_id, request.query)
        return QuestionsResponse(
            prefilled=result["prefilled"],
            questions=result["questions"]
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.post("/generate", response_model=DraftResponse)
def generate_draft(
    request: DraftGenerateRequest,
    db: Session = Depends(get_db)
):
    """Generate final draft from template and answers."""
    service = DraftService(db)
    
    try:
        instance = service.generate_draft(
            template_id=request.template_id,
            user_query=request.user_query,
            answers=request.answers
        )
        
        return DraftResponse(
            instance_id=instance.id,
            draft_md=instance.draft_md,
            template_id=instance.template_id
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
