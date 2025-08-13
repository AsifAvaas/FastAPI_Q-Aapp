from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from dotenv import load_dotenv
import os

load_dotenv()


URL_Database=os.getenv("DATASBASE_URI")

engine=create_engine(URL_Database)
SessoinLocal=sessionmaker(autoflush=False,bind=engine)


def get_db():
    db=SessoinLocal()
    try:
        yield db
    finally:
        db.close()