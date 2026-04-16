from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base_class import Base

class Syllabus(Base):
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, nullable=True)
    level = Column(Integer, default=1) # 1: Paper, 2: Subject, 3: Topic, 4: Subtopic
    
    parent_id = Column(Integer, ForeignKey("syllabus.id"), nullable=True)
    parent = relationship("Syllabus", remote_side=[id], back_populates="children")
    children = relationship("Syllabus", back_populates="parent")
    
    # Relationship to Qdrant/Neo4j can be handled via external IDs or just semantic matching
    # but here we'll store a unique identifier for knowledge graph mapping
    kg_id = Column(String, nullable=True, unique=True)
