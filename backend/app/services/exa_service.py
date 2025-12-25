"""
exa.ai service for web search (bonus feature).
Created by UOIONHHC
"""
from typing import List, Dict, Any, Optional
import requests
from app.config import settings

class ExaService:
    """Service for exa.ai web search."""
    
    def __init__(self):
        self.api_key = settings.EXA_API_KEY
        self.base_url = "https://api.exa.ai"
    
    def search_similar_documents(self, query: str, num_results: int = 3) -> List[Dict[str, Any]]:
        """
        Search for similar documents on the web.
        
        Args:
            query: Search query
            num_results: Number of results to return
        
        Returns:
            List of document results with URLs and metadata
        """
        if not self.api_key:
            raise ValueError("EXA_API_KEY not configured")
        
        headers = {
            "x-api-key": self.api_key,
            "Content-Type": "application/json"
        }
        
        # Construct search query
        search_query = f"{query} filetype:pdf OR filetype:docx"
        
        payload = {
            "query": search_query,
            "num_results": num_results,
            "type": "neural",
            "use_autoprompt": True
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/search",
                headers=headers,
                json=payload,
                timeout=30
            )
            response.raise_for_status()
            
            results = response.json()
            
            # Format results
            documents = []
            for item in results.get("results", []):
                documents.append({
                    "url": item.get("url"),
                    "title": item.get("title", ""),
                    "snippet": item.get("text", "")[:200] if item.get("text") else "",
                    "score": item.get("score", 0.0)
                })
            
            return documents
        except Exception as e:
            raise ValueError(f"Error searching exa.ai: {str(e)}")
    
    def get_document_content(self, url: str) -> Optional[bytes]:
        """
        Download document content from URL.
        
        Args:
            url: URL of the document to download
            
        Returns:
            Document content as bytes, or None if download fails
        """
        try:
            response = requests.get(url, timeout=30, allow_redirects=True)
            response.raise_for_status()
            
            # Check if it's a document
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' in content_type or 'docx' in content_type or url.endswith(('.pdf', '.docx')):
                return response.content
            else:
                # Try to download anyway if URL suggests it's a document
                if url.endswith(('.pdf', '.docx')):
                    return response.content
                return None
        except Exception as e:
            print(f"Error downloading document from {url}: {str(e)}")
            return None
    
    def process_web_document(
        self, 
        url: str, 
        document_parser, 
        gemini_service, 
        text_processor,
        db_session,
        template_service
    ) -> Optional[Dict[str, Any]]:
        """
        Full pipeline: Download → Parse → Extract → Create Template.
        
        Args:
            url: URL of document to process
            document_parser: DocumentParser instance
            gemini_service: GeminiService instance
            text_processor: Text processing utilities
            db_session: Database session
            template_service: TemplateService instance
            
        Returns:
            Dictionary with template_id and metadata, or None if processing fails
        """
        try:
            # 1. Download document
            doc_content = self.get_document_content(url)
            if not doc_content:
                return None
            
            # 2. Save to temporary file
            import tempfile
            import os
            
            # Determine file extension from URL
            ext = '.pdf' if url.endswith('.pdf') or 'pdf' in url.lower() else '.docx'
            
            with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
                tmp_file.write(doc_content)
                tmp_file_path = tmp_file.name
            
            try:
                # 3. Parse document
                mime_type = "application/pdf" if ext == '.pdf' else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                extracted_text = document_parser.parse_file(tmp_file_path, mime_type)
                
                # 4. Clean text
                from app.utils.text_processing import clean_text, chunk_text
                cleaned_text = clean_text(extracted_text)
                
                # 5. Chunk if needed (for processing)
                chunks = chunk_text(cleaned_text)
                
                # 6. Extract variables (same as upload flow)
                all_variables = []
                all_tags = []
                
                for i, chunk in enumerate(chunks):
                    existing_vars = [{"key": v["key"]} for v in all_variables] if i > 0 else None
                    try:
                        result = gemini_service.extract_variables(chunk, existing_vars)
                        
                        # Merge variables
                        for var in result.get("variables", []):
                            if not any(v["key"] == var["key"] for v in all_variables):
                                all_variables.append(var)
                        
                        # Merge tags
                        tags = result.get("similarity_tags", [])
                        all_tags.extend(tags)
                    except Exception as e:
                        print(f"Warning: Gemini extraction failed for chunk {i+1}: {str(e)}")
                        if i == 0 and len(all_variables) == 0:
                            return None
                        continue
                
                # Deduplicate tags
                all_tags = list(set(all_tags))
                
                # 7. Create template body
                template_body = cleaned_text
                for var in all_variables:
                    example = var.get("example", "")
                    if example:
                        example_str = str(example)
                        if example_str:
                            template_body = template_body.replace(example_str, f"{{{{{var['key']}}}}}")
                
                # 8. Generate template title from URL
                from urllib.parse import urlparse
                parsed_url = urlparse(url)
                filename = os.path.basename(parsed_url.path) or "web_document"
                title = filename.replace('.pdf', '').replace('.docx', '').replace('_', ' ').title()
                title = f"Web: {title}" if not title.startswith("Web:") else title
                
                # 9. Create template automatically
                from app.schemas import TemplateCreate, VariableDefinition
                
                template_data = TemplateCreate(
                    title=title,
                    file_description=f"Auto-created from web search: {url}",
                    jurisdiction=None,
                    doc_type=None,
                    body_md=template_body,  # Store full template body
                    variables=[
                        VariableDefinition(
                            key=v["key"],
                            label=v["label"],
                            description=v.get("description"),
                            example=v.get("example"),
                            required=v.get("required", True),
                            dtype=v.get("dtype")
                        )
                        for v in all_variables
                    ],
                    similarity_tags=all_tags
                )
                
                template = template_service.create_template(template_data)
                
                return {
                    "template_id": template.id,
                    "title": template.title,
                    "url": url,
                    "variables_count": len(all_variables)
                }
                
            finally:
                # Clean up temp file
                try:
                    os.unlink(tmp_file_path)
                except:
                    pass
                    
        except Exception as e:
            print(f"Error processing web document from {url}: {str(e)}")
            return None

