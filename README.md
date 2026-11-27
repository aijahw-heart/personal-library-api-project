# Personal Library API

A REST API for managing a personal library using FastAPI and SQLite,
with a Typer client for command-line interaction.

## Setup

1. Install dependencies: `pip install -r requirements.txt`
2. Run the API: `uvicorn main:app --reload`
3. Access API docs: `http://127.0.0.1:8000/docs`
4. Run Typer client: `python client.py [command]`
5. Back up database:
   `python -c "from backup_s3 import backup_to_s3; backup_to_s3()"`

## Endpoints

- POST `/books/`: Create a book
- GET `/books/`: List all books
- GET `/books/{id}`: Get a specific book
- PUT `/books/{id}`: Update a book
- DELETE `/books/{id}`: Delete a book

## Additional Features

- GET `/books/author/{author}`: Search by author
- GET `/books/year/{start_year}/{end_year}`: Filter by year range
- Validation: Publication year must be between 1800 and 2025
- GET `/books/?skip=0&limit=2`: Pagination
- POST `/books/{id}/cover`: Upload a book cover to AWS S3

## Typer Commands

- `python client.py create-book "Book Title" "Author Name" 2020`
- `python client.py get-books`
- `python client.py get-book 1`
- `python client.py update-book 1 "New Title" "New Author" 2021`
- `python client.py delete-book 1`

## Cloud Backup

AWS S3 is used to back up the SQLite database and store book covers.
The database is uploaded to the library-db-backup bucket.
AWS credentials must be configured before running the backup.
