from sqlalchemy import Boolean,Column,Integer,String, ForeignKey
from sqlalchemy.ext.declarative import declarative_base

Base=declarative_base()

class Questions(Base):
    __tablename__='questions'
    id=Column(Integer,primary_key=True,index=True)
    question_text=Column(String, index=True)


class Choices(Base):
    __tablename__='choices'
    id=Column(Integer,primary_key=True,index=True)
    choice_text=Column(String, index=True)
    is_correct=Column(Boolean,default=False)
    question_id=Column(Integer,ForeignKey("questions.id"))

class Users(Base):
    __tablename__='users'
    id=Column(Integer,primary_key=True,index=True)
    username=Column(String,index=True)
    email=Column(String,index=True)
    password=Column(String,index=True)


