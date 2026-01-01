from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from source.database.db import get_db
from source.services.user import get_profile, create_profile
from source.schemas.user import UserResponse, UserCreateRequest
router = APIRouter(
    prefix="/user",
    tags=["user"]
)

@router.get("/", response_model=UserResponse)
def get_user(user_id: str, db: Session = Depends(get_db)):
    return get_profile(db, user_id)

@router.post("/")
def create_user( data: UserCreateRequest, db: Session = Depends(get_db)):
    try:
        return create_profile(db, data)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))