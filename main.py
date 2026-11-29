from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from database import Book, get_db
import boto3
import uuid
app = FastAPI(title="Personal Library API",
              description="API for managing a personal library")

class BookModel(BaseModel):
    title: str
    author: str

    # Feature 3: Validation
    year: int = Field(ge=1800, le=2025)


@app.post("/books/", response_model=BookModel)
def create_book(book: BookModel, db: Session = Depends(get_db)):
    db_book = Book(title=book.title, author=book.author, year=book.year)
    db.add(db_book)
    db.commit()
    db.refresh(db_book)
    return db_book


# Feature 4: Pagination
@app.get("/books/")
def get_books(skip: int = 0, limit: int = 10,
              db: Session = Depends(get_db)):
    return db.query(Book).offset(skip).limit(limit).all()


@app.get("/books/{book_id}")
def get_book(book_id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == book_id).first()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book


@app.put("/books/{book_id}", response_model=BookModel)
def update_book(book_id: int, book: BookModel,
                db: Session = Depends(get_db)):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    db_book.title = book.title
    db_book.author = book.author
    db_book.year = book.year
    db.commit()
    return db_book


@app.delete("/books/{book_id}")
def delete_book(book_id: int, db: Session = Depends(get_db)):
    db_book = db.query(Book).filter(Book.id == book_id).first()
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    db.delete(db_book)
    db.commit()
    return {"message": "Book deleted"}


# Feature 1: Search by Author
@app.get("/books/author/{author}")
def search_by_author(author: str, db: Session = Depends(get_db)):
    return db.query(Book).filter(
        Book.author.ilike(f"%{author}%")).all()


# Feature 2: Year Range Filter
@app.get("/books/year/{start_year}/{end_year}")
def year_range(start_year: int, end_year: int,
               db: Session = Depends(get_db)):
    return db.query(Book).filter(
        Book.year.between(start_year, end_year)).all()


# Feature 5: Book Cover Upload
@app.post("/books/{book_id}/cover")
def upload_cover(book_id: int, file: UploadFile = File(...),
                 db: Session = Depends(get_db)):
    db_book = db.query(Book).filter(Book.id == book_id).first()

    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")

    s3 = boto3.client('s3')
    filename = f"{uuid.uuid4()}_{file.filename}"

    s3.upload_fileobj(file.file, 'library-db-backup-874726179033-us-east-2-an', filename)

    db_book.cover_url = f"https://library-db-backup-874726179033-us-east-2-an.s3.us-east-2.amazonaws.com/{filename}"
    db.commit()

    return {"cover_url": db_book.cover_url}