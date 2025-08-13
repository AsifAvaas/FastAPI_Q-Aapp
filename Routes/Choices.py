from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
import models
from database import get_db

router = APIRouter(prefix="/choices", tags=["Choices"])

@router.get("/{question_id}")
async def read_choices(question_id: int, db: Session = Depends(get_db)):
    result = db.query(models.Choices).filter(models.Choices.question_id == question_id).all()
    if not result:
        raise HTTPException(status_code=404, detail="No choices found for this question.")
    return result