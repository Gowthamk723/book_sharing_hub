from fastapi import APIRouter, Depends, HTTPException, status, Query
from bson import ObjectId
from typing import List, Optional
from datetime import datetime, timezone

from app.core.database import get_database
from app.schemas.book import BookCreate, BookUpdate, BookResponse, BookState
from app.schemas.user import UserResponse
from app.core.dependencies import get_current_user

router = APIRouter()

def serialize_book(book) -> BookResponse:
    owner = book.get("owner_info", [{}])[0] if book.get("owner_info") else {}
    borrower = book.get("borrower_info", [{}])[0] if book.get("borrower_info") else {}
    
    return BookResponse(
        id=str(book["_id"]),
        title=book["title"],
        author=book["author"],
        genre=book["genre"],
        cover_url=book.get("cover_url", ""),
        status=book["status"],
        owner_id=str(book["owner_id"]),
        owner_name=owner.get("name"),
        owner_email=owner.get("email"),
        borrower_id=str(book["borrower_id"]) if book.get("borrower_id") else None,
        borrower_name=borrower.get("name"),
        borrower_email=borrower.get("email"),
        created_at=book.get("created_at", datetime.now(timezone.utc)),
        updated_at=book.get("updated_at", datetime.now(timezone.utc))
    )

async def fetch_book_aggregated(db, book_id: ObjectId):
    pipeline = [
        {"$match": {"_id": book_id}},
        {"$lookup": {"from": "users", "localField": "owner_id", "foreignField": "_id", "as": "owner_info"}},
        {"$lookup": {"from": "users", "localField": "borrower_id", "foreignField": "_id", "as": "borrower_info"}}
    ]
    cursor = db["books"].aggregate(pipeline)
    books = await cursor.to_list(length=1)
    return books[0] if books else None

@router.get("/", response_model=List[BookResponse])
async def list_books(
    search: Optional[str] = Query(None),
    status_filter: Optional[BookState] = Query(None), # Fixed: No default AVAILABLE
    db = Depends(get_database)
):
    query = {}
    if status_filter:
        query["status"] = status_filter.value
    
    if search:
        query["$or"] = [
            {"title": {"$regex": search, "$options": "i"}},
            {"author": {"$regex": search, "$options": "i"}},
            {"genre": {"$regex": search, "$options": "i"}},
        ]
        
    pipeline = [
        {"$match": query},
        {"$lookup": {"from": "users", "localField": "owner_id", "foreignField": "_id", "as": "owner_info"}},
        {"$lookup": {"from": "users", "localField": "borrower_id", "foreignField": "_id", "as": "borrower_info"}}
    ]
        
    books_cursor = db["books"].aggregate(pipeline)
    books = await books_cursor.to_list(length=100)
    return [serialize_book(b) for b in books]

@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(book_in: BookCreate, current_user: UserResponse = Depends(get_current_user)):
    db = get_database()
    book_dict = book_in.model_dump()
    book_dict.update({
        "owner_id": ObjectId(current_user.id),
        "status": BookState.AVAILABLE.value,
        "borrower_id": None,
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc)
    })
    
    result = await db["books"].insert_one(book_dict)
    created_book = await fetch_book_aggregated(db, result.inserted_id)
    return serialize_book(created_book)

@router.get("/{book_id}", response_model=BookResponse)
async def get_book(book_id: str):
    db = get_database()
    if not ObjectId.is_valid(book_id):
        raise HTTPException(status_code=400, detail="Invalid book ID")
    book = await fetch_book_aggregated(db, ObjectId(book_id))
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return serialize_book(book)

@router.patch("/{book_id}/status", response_model=BookResponse)
async def update_book_status(
    book_id: str, 
    new_status: BookState,
    current_user: UserResponse = Depends(get_current_user)
):
    db = get_database()
    if not ObjectId.is_valid(book_id):
        raise HTTPException(status_code=400, detail="Invalid book ID")
        
    book = await db["books"].find_one({"_id": ObjectId(book_id)})
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
        
    is_owner = str(book["owner_id"]) == current_user.id
    current_status = BookState(book["status"])
    
    update_data = {"status": new_status.value, "updated_at": datetime.now(timezone.utc)}

    if new_status == BookState.REQUESTED:
        if is_owner:
            raise HTTPException(status_code=403, detail="Owner cannot request their own book")
        if current_status != BookState.AVAILABLE:
            raise HTTPException(status_code=400, detail="Book is not available to request")
        update_data["borrower_id"] = ObjectId(current_user.id)
        
    elif new_status == BookState.LENT:
        if not is_owner:
            raise HTTPException(status_code=403, detail="Only owner can accept a request")
        if current_status != BookState.REQUESTED:
            raise HTTPException(status_code=400, detail="Book must be requested before lending")
            
    elif new_status == BookState.AVAILABLE:
        if not is_owner:
            raise HTTPException(status_code=403, detail="Only owner can perform this action")
        
        if current_status in [BookState.REQUESTED, BookState.LENT]:
            update_data["borrower_id"] = None
        elif current_status == BookState.UNAVAILABLE:
            pass
        else:
            raise HTTPException(status_code=400, detail="Invalid transition to Available")
            
    elif new_status == BookState.UNAVAILABLE:
        if not is_owner:
            raise HTTPException(status_code=403, detail="Only owner can mark unavailable")
        if current_status != BookState.AVAILABLE:
            raise HTTPException(status_code=400, detail="Book must be available to mark unavailable")

    await db["books"].update_one(
        {"_id": ObjectId(book_id)},
        {"$set": update_data}
    )
    
    updated_book = await fetch_book_aggregated(db, ObjectId(book_id))
    return serialize_book(updated_book)
