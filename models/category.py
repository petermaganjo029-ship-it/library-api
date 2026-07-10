from typing import List, Optional
from sqlmodel import SQLModel, Field, Relationship
from models.book import Book  # ✅ ADD THIS

class Category(SQLModel, table=True):
    """Category model for classifying books"""
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True, min_length=2, max_length=50)
    
    # Relationship to books
    books: List["Book"] = Relationship(back_populates="category")

class CategoryCreate(SQLModel):
    """Model for creating a new category"""
    name: str = Field(min_length=2, max_length=50)