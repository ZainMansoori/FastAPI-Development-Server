from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv("config.env")  # Load environment variables

# Create DB connection URL
SQLALCHEMY_DB_URL = f'postgresql://{os.getenv("PG_USERNAME")}:{os.getenv("PASSWORD")}@{os.getenv("HOSTNAME")}/{os.getenv("DATABASE")}'

engine = create_engine(SQLALCHEMY_DB_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()