from fastapi import APIRouter,HTTPException,Depends
from schemas import UserBase,LoginRequest
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(prefix="/users", tags=["Users"])

@router.post('/')
async def create_user(user: UserBase,  db: Session= Depends(get_db)):
    new_user = models.Users(
        username=user.username,
        email=user.email,
        password=user.password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message":"User created successfully."}

@router.get('/{user_id}')
async def get_user_data(user_id: int,db: Session= Depends(get_db)):
    user=db.query(models.Users).filter(models.Users.id==user_id).first()
    return user

@router.post('/login')
async def login_user(user: LoginRequest, db: Session=Depends(get_db)):
    db_user=db.query(models.Users).filter(
        models.Users.email==user.email
    ).first()
    if not db_user:
        raise HTTPException(status_code=404,detail="Email ID not found.")
    
    if db_user.password!=user.password:
        raise HTTPException(status_code=404,detail="Invalid Password.")
    
    return {"message": "Login successful", "user_id": db_user.id}