from fastapi import FastAPI,UploadFile,File,HTTPException
from Routes import Question,Choices,Users,Cloudinary
import models
from database import engine






app=FastAPI()
models.Base.metadata.create_all(bind=engine)






@app.get("/")
async def root():
    return {"message": "FastAPI Q&A app is running"}


app.include_router(Question.router)
app.include_router(Choices.router)
app.include_router(Users.router)
app.include_router(Cloudinary.router)



