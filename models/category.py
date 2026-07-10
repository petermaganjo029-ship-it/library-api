from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional

class Category(SQLModel, table=True):
    """Category model for classifying books"""
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True, min_length=2, max_length=50)
   
    books: List["Book"] = Relationship(back_populates="category")

class CategoryCreate(SQLModel):
    """Model for creating a new category"""
    name: str = Field(min_length=2, max_length=50)