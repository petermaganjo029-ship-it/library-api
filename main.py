from fastapi import FastAPI, HTTPException, Depends
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
from database.session import get_session, engine
from models.book import Book, BookCreate, BookUpdate
from models.category import Category, CategoryCreate

# Create tables (first time only)
from sqlmodel import SQLModel
SQLModel.metadata.create_all(engine)

app = FastAPI(
    title="Library API",
    description="A simple library management API",
    version="1.0.0"
)

@app.get("/")
def root():
    return {"message": "Welcome to the Library API"}

# -------- Book Endpoints --------
@app.post("/books", response_model=Book)
def create_book(book: BookCreate, session: Session = Depends(get_session)):
    """Create a new book"""
    if book.category_id:
        category = session.get(Category, book.category_id)
        if not category:
            raise HTTPException(status_code=400, detail="Category not found")
    
    db_book = Book(**book.dict())
    session.add(db_book)
    session.commit()
    session.refresh(db_book)
    return db_book

@app.get("/books", response_model=List[Book])
def list_books(
    skip: int = 0,
    limit: int = 10,
    available: bool = None,
    category_id: int = None,
    session: Session = Depends(get_session)
):
    """List all books with optional filters"""
    query = select(Book)
    if available is not None:
        query = query.where(Book.available == available)
    if category_id is not None:
        query = query.where(Book.category_id == category_id)
    return session.exec(query.offset(skip).limit(limit)).all()

@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int, session: Session = Depends(get_session)):
    """Get a specific book by ID"""
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

# Exercise 2: Search endpoint
@app.get("/books/search", response_model=List[Book])
def search_books(
    q: str = None,
    author: Optional[str] = None,
    title: Optional[str] = None,
    session: Session = Depends(get_session)
):
    """Search for books by author or title"""
    query = select(Book)
    
    if q:
        query = query.where(
            (Book.author.contains(q)) | (Book.title.contains(q))
        )
    
    if author:
        query = query.where(Book.author.contains(author))
    
    if title:
        query = query.where(Book.title.contains(title))
    
    return session.exec(query).all()

# Exercise 3: Update endpoint
@app.patch("/books/{book_id}", response_model=Book)
def update_book(
    book_id: int,
    book_update: BookUpdate,
    session: Session = Depends(get_session)
):
    """Update a book (partial update supported)"""
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    update_data = book_update.dict(exclude_unset=True)
    
    if 'category_id' in update_data and update_data['category_id'] is not None:
        category = session.get(Category, update_data['category_id'])
        if not category:
            raise HTTPException(status_code=400, detail="Category not found")
    
    for field, value in update_data.items():
        setattr(book, field, value)
    
    book.updated_at = datetime.utcnow()
    session.commit()
    session.refresh(book)
    return book

@app.delete("/books/{book_id}")
def delete_book(book_id: int, session: Session = Depends(get_session)):
    """Delete a book"""
    book = session.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    session.delete(book)
    session.commit()
    return {"message": f"Book {book_id} deleted successfully"}

# -------- Category Endpoints (Exercise 1) --------
@app.post("/categories", response_model=Category)
def create_category(category: CategoryCreate, session: Session = Depends(get_session)):
    """Create a new category"""
    db_category = Category(**category.dict())
    session.add(db_category)
    session.commit()
    session.refresh(db_category)
    return db_category

@app.get("/categories", response_model=List[Category])
def list_categories(session: Session = Depends(get_session)):
    """List all categories"""
    query = select(Category)
    return session.exec(query).all()

@app.get("/categories/{category_id}", response_model=Category)
def get_category(category_id: int, session: Session = Depends(get_session)):
    """Get a specific category by ID"""
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category

@app.get("/categories/{category_id}/books", response_model=List[Book])
def get_books_by_category(category_id: int, session: Session = Depends(get_session)):
    """Get all books in a category"""
    category = session.get(Category, category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return category.books