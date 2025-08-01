from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Use the correct credentials from docker-compose.yml
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://airmax1user:airmax1pass@127.0.0.1:5432/airmax1finder")

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

async def create_tables():
    from backend.models.deals import Base
    Base.metadata.create_all(bind=engine)
