"""
Pydantic schemas for request/response validation.
Created by UOIONHHC
"""
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime

# Variable schemas
class VariableDefinition(BaseModel):
    key: str = Field(..., description="Variable key in snake_case")
    label: str = Field(..., description="Human-readable label")
    description: Optional[str] = None
    example: Optional[str] = None
    required: bool = True
    dtype: Optional[str] = None
    regex: Optional[str] = None
    enum_values: Optional[List[str]] = None

# Template schemas
class TemplateCreate(BaseModel):
    title: str
    file_description: Optional[str] = None
    jurisdiction: Optional[str] = None
    doc_type: Optional[str] = None
    body_md: str
    variables: List[VariableDefinition]
    similarity_tags: Optional[List[str]] = []

class TemplateResponse(BaseModel):
    id: str
    title: str
    file_description: Optional[str]
    jurisdiction: Optional[str]
    doc_type: Optional[str]
    body_md: str
    similarity_tags: Optional[List[str]]
    variables: List[VariableDefinition]
    created_at: datetime
    
    class Config:
        from_attributes = True

class TemplateListItem(BaseModel):
    id: str
    title: str
    doc_type: Optional[str]
    jurisdiction: Optional[str]
    variable_count: int
    created_at: datetime
    
    class Config:
        from_attributes = True

# Upload schemas
class UploadResponse(BaseModel):
    document_id: int
    extracted_text: str
    detected_variables: List[VariableDefinition]
    similarity_tags: List[str]
    preview_template: str

# Draft schemas
class DraftMatchRequest(BaseModel):
    query: str

class TemplateMatch(BaseModel):
    template_id: str
    title: str
    score: float
    justification: str
    preview: str

class WebSearchResult(BaseModel):
    url: str
    title: str
    snippet: str
    score: float

class DraftMatchResponse(BaseModel):
    matches: List[TemplateMatch]
    alternatives: List[TemplateMatch] = []
    web_results: List[WebSearchResult] = []  # Bonus feature: web search results

class DraftGenerateRequest(BaseModel):
    template_id: str
    user_query: str
    answers: Dict[str, Any]

class QuestionItem(BaseModel):
    variable_key: str
    question: str
    example: Optional[str] = None
    required: bool = True

class QuestionsResponse(BaseModel):
    prefilled: Dict[str, Any] = {}
    questions: List[QuestionItem]

class DraftResponse(BaseModel):
    instance_id: int
    draft_md: str
    template_id: str

# History schemas
class InstanceListItem(BaseModel):
    id: int
    template_id: str
    template_title: str
    user_query: str
    created_at: datetime
    preview: str
    
    class Config:
        from_attributes = True

class InstanceDetail(BaseModel):
    id: int
    template_id: str
    template_title: str
    user_query: str
    answers_json: Dict[str, Any]
    draft_md: str
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True

