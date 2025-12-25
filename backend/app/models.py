"""
Database models (SQLAlchemy ORM).
Created by UOIONHHC
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Template(Base):
    __tablename__ = "templates"
    
    id = Column(String, primary_key=True, index=True)
    title = Column(String, nullable=False)
    file_description = Column(Text)
    jurisdiction = Column(String)
    doc_type = Column(String)
    body_md = Column(Text, nullable=False)
    similarity_tags = Column(JSON)  # Array of strings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    variables = relationship("TemplateVariable", back_populates="template", cascade="all, delete-orphan")
    instances = relationship("Instance", back_populates="template")

class TemplateVariable(Base):
    __tablename__ = "template_variables"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    template_id = Column(String, ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    key = Column(String, nullable=False)  # snake_case
    label = Column(String, nullable=False)
    description = Column(Text)
    example = Column(String)
    required = Column(Boolean, default=True)
    dtype = Column(String)  # string, date, number, currency
    regex = Column(String)  # Optional validation regex
    enum_values = Column(JSON)  # Optional array of allowed values
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    template = relationship("Template", back_populates="variables")

class Document(Base):
    __tablename__ = "documents"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    filename = Column(String, nullable=False)
    mime_type = Column(String)
    raw_text = Column(Text)
    file_path = Column(String)  # Optional: path to stored file
    file_size = Column(Integer)  # Size in bytes
    embedding = Column(JSON)  # Optional: vector embeddings
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Instance(Base):
    __tablename__ = "instances"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    template_id = Column(String, ForeignKey("templates.id"), nullable=False)
    user_query = Column(Text, nullable=False)
    answers_json = Column(JSON, nullable=False)  # Dictionary of variable values
    draft_md = Column(Text, nullable=False)
    status = Column(String, default="completed")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    template = relationship("Template", back_populates="instances")

