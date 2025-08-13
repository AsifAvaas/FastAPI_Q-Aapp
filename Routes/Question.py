from fastapi import APIRouter,HTTPException,Depends
from schemas import QuestionBase
from sqlalchemy.orm import Session
from database import get_db
import models

router = APIRouter(prefix="/questions", tags=["Questions"])

@router.post('/')
async def create_questions(question: QuestionBase, db: Session= Depends(get_db)):
    db_question=models.Questions(question_text=question.question_text)
    db.add(db_question)
    db.commit()
    db.refresh(db_question)
    for choice in question.choices:
        db_choice= models.Choices(choice_text=choice.choice_text,is_correct=choice.is_correct,question_id=db_question.id)
        db.add(db_choice)
        db.commit()
    return {"message": "Question created successfully", "question_id": db_question.id}


@router.get('/{question_id}')
async def read_question(question_id:int, db:Session= Depends(get_db)):
    result= db.query(models.Questions).filter(models.Questions.id==question_id).first()
    if not result:
        raise HTTPException(status_code=404,detail="Question not found.")
    return result 
