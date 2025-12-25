"""
Upload route for document processing.
Created by UOIONHHC
"""
import os
import tempfile
from fastapi import APIRouter, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Document
from app.schemas import UploadResponse, VariableDefinition
from app.services.document_parser import DocumentParser
from app.services.gemini_service import GeminiService
from app.utils.text_processing import chunk_text, clean_text
from app.config import settings

router = APIRouter(prefix="/upload", tags=["upload"])

@router.post("", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    Upload and process a document (DOCX/PDF).
    Extracts text, identifies variables, and returns preview.
    """
    # Validate file type
    if file.content_type not in [
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/pdf"
    ] and not (file.filename.endswith('.docx') or file.filename.endswith('.pdf')):
        raise HTTPException(status_code=400, detail="Only DOCX and PDF files are allowed")
    
    # Validate file size
    file_content = await file.read()
    if len(file_content) > settings.MAX_UPLOAD_SIZE:
        raise HTTPException(status_code=400, detail=f"File size exceeds {settings.MAX_UPLOAD_SIZE} bytes")
    
    # Save to temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file.filename)[1]) as tmp_file:
        tmp_file.write(file_content)
        tmp_file_path = tmp_file.name
    
    try:
        # Parse document
        parser = DocumentParser()
        mime_type, file_size = parser.get_file_info(tmp_file_path)
        
        try:
            raw_text = parser.parse_file(tmp_file_path, mime_type)
        except Exception as parse_error:
            raise HTTPException(
                status_code=400, 
                detail=f"Error parsing document: {str(parse_error)}. Please ensure the file is a valid {mime_type} file."
            )
        
        if not raw_text or len(raw_text.strip()) == 0:
            raise HTTPException(
                status_code=400,
                detail="Document appears to be empty or could not extract text. Please check if the file is valid."
            )
        
        cleaned_text = clean_text(raw_text)
        
        # Save document record
        document = Document(
            filename=file.filename,
            mime_type=mime_type,
            raw_text=cleaned_text,
            file_size=file_size
        )
        db.add(document)
        db.commit()
        db.refresh(document)
        
        # Extract variables using Gemini
        gemini = GeminiService()
        
        # Chunk if needed
        chunks = chunk_text(cleaned_text, max_chunk_size=50000)
        
        all_variables = []
        all_tags = []
        
        for i, chunk in enumerate(chunks):
            existing_vars = [{"key": v["key"]} for v in all_variables] if i > 0 else None
            try:
                result = gemini.extract_variables(chunk, existing_vars)
            except Exception as e:
                # If Gemini fails, continue with what we have or raise error
                print(f"Warning: Gemini extraction failed for chunk {i+1}: {str(e)}")
                if i == 0 and len(all_variables) == 0:
                    # First chunk failed and no variables yet - this is critical
                    raise HTTPException(
                        status_code=500,
                        detail=f"Failed to extract variables from document: {str(e)}"
                    )
                # For subsequent chunks, continue with existing variables
                continue
            
            # Merge variables (avoid duplicates)
            for var in result.get("variables", []):
                if not any(v["key"] == var["key"] for v in all_variables):
                    all_variables.append(var)
            
            # Merge tags
            tags = result.get("similarity_tags", [])
            all_tags.extend(tags)
        
        # Deduplicate tags
        all_tags = list(set(all_tags))
        
        # Create template body (simplified - replace example values)
        template_body = cleaned_text
        for var in all_variables:
            example = var.get("example", "")
            if example:
                # Convert example to string (it might be int, float, etc.)
                example_str = str(example)
                if example_str:
                    template_body = template_body.replace(example_str, f"{{{{{var['key']}}}}}")
        
        # Format as Markdown with YAML front-matter
        variables_yaml = "\n".join([
            f"  - key: {v['key']}\n    label: {v['label']}\n    description: {v.get('description', '')}\n    example: \"{v.get('example', '')}\"\n    required: {str(v.get('required', True)).lower()}"
            for v in all_variables
        ])
        
        preview_template = f"""---
template_id: tpl_auto_generated
title: {file.filename}
file_description: Auto-generated from uploaded document
jurisdiction: null
doc_type: null
variables:
{variables_yaml}
similarity_tags: {all_tags}
---

{template_body[:500]}...
"""
        
        # Convert to schema format
        detected_variables = [
            VariableDefinition(
                key=v["key"],
                label=v["label"],
                description=v.get("description"),
                example=v.get("example"),
                required=v.get("required", True),
                dtype=v.get("dtype")
            )
            for v in all_variables
        ]
        
        # Truncate preview template if too long (keep first 5000 chars)
        truncated_preview = preview_template[:5000] + "..." if len(preview_template) > 5000 else preview_template
        
        return UploadResponse(
            document_id=document.id,
            extracted_text=cleaned_text[:1000] + "..." if len(cleaned_text) > 1000 else cleaned_text,
            detected_variables=detected_variables,
            similarity_tags=all_tags,
            preview_template=truncated_preview
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        import traceback
        error_details = str(e)
        traceback_str = traceback.format_exc()
        print(f"Upload error: {error_details}")
        print(f"Traceback: {traceback_str}")
        raise HTTPException(
            status_code=500, 
            detail=f"Error processing document: {error_details}. Please check the file format and try again."
        )
    
    finally:
        # Clean up temp file
        if os.path.exists(tmp_file_path):
            try:
                os.unlink(tmp_file_path)
            except Exception:
                pass  # Ignore cleanup errors

