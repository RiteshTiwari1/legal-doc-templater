"""
Document parsing service (DOCX/PDF).
Created by UOIONHHC
"""
import os
from typing import Tuple
from docx import Document as DocxDocument
import PyPDF2
import io

class DocumentParser:
    """Parse DOCX and PDF files to extract text."""
    
    @staticmethod
    def parse_docx(file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = DocxDocument(file_path)
            text_parts = []
            
            # Extract text from paragraphs
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text_parts.append(paragraph.text)
            
            # Extract text from tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        if cell.text.strip():
                            text_parts.append(cell.text)
            
            return '\n\n'.join(text_parts)
        except Exception as e:
            raise ValueError(f"Error parsing DOCX file: {str(e)}")
    
    @staticmethod
    def parse_pdf(file_path: str) -> str:
        """Extract text from PDF file."""
        try:
            text_parts = []
            with open(file_path, 'rb') as file:
                try:
                    pdf_reader = PyPDF2.PdfReader(file)
                except Exception as e:
                    raise ValueError(f"Failed to read PDF file. The file may be corrupted or encrypted: {str(e)}")
                
                if len(pdf_reader.pages) == 0:
                    raise ValueError("PDF file appears to be empty (no pages found)")
                
                for i, page in enumerate(pdf_reader.pages):
                    try:
                        text = page.extract_text()
                        if text and text.strip():
                            text_parts.append(text)
                    except Exception as e:
                        # Continue with other pages if one fails
                        print(f"Warning: Could not extract text from page {i+1}: {str(e)}")
                        continue
            
            if not text_parts:
                raise ValueError("Could not extract any text from PDF. The PDF may be image-based or encrypted.")
            
            return '\n\n'.join(text_parts)
        except ValueError:
            # Re-raise ValueError as-is
            raise
        except Exception as e:
            raise ValueError(f"Error parsing PDF file: {str(e)}")
    
    @staticmethod
    def parse_file(file_path: str, mime_type: str) -> str:
        """
        Parse file based on MIME type.
        
        Returns:
            Extracted text content
        """
        if mime_type == "application/vnd.openxmlformats-officedocument.wordprocessingml.document" or file_path.endswith('.docx'):
            return DocumentParser.parse_docx(file_path)
        elif mime_type == "application/pdf" or file_path.endswith('.pdf'):
            return DocumentParser.parse_pdf(file_path)
        else:
            raise ValueError(f"Unsupported file type: {mime_type}")
    
    @staticmethod
    def get_file_info(file_path: str) -> Tuple[str, int]:
        """Get MIME type and file size."""
        mime_type = "application/pdf" if file_path.endswith('.pdf') else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        file_size = os.path.getsize(file_path)
        return mime_type, file_size

