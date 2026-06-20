from fastapi import APIRouter, HTTPException, Depends
from typing import List
from models.user import User, UserCreate
from services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.get("/", response_model=List[User])
async def list_users(svc: UserService = Depends()):
    return await svc.list_users()

@router.post("/", response_model=User, status_code=201)
async def create_user(data: UserCreate, svc: UserService = Depends()):
    return await svc.create_user(data)

@router.get("/{user_id}", response_model=User)
async def get_user(user_id: int, svc: UserService = Depends()):
    user = await svc.get_user(user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return user

@router.delete("/{user_id}", status_code=204)
async def delete_user(user_id: int, svc: UserService = Depends()):
    deleted = await svc.delete_user(user_id)
    if not deleted:
        raise HTTPException(404, "User not found")
