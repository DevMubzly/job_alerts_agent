import os
from sqlalchemy import create_engine, Column, String, DateTime, func, Integer
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from config import config

engine = create_engine(config.DATABASE_URL)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

class ProcessedJob(Base):
    __tablename__ = "processed_job"
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    url = Column(String, unique=True, nullable=False, index=True)
    date_created = Column(DateTime(timezone=True), server_default=func.now())

def init_db():
    Base.metadata.create_all(bind=engine)

def job_exists(job_url: str) -> bool:
    db = SessionLocal()
    try: 
        existing_job = db.query(ProcessedJob).filter(ProcessedJob.url == job_url).first()
        return existing_job is not None
    finally:
        db.close()

def add_job(job_url: str):
    if job_exists(job_url):
        return {"message": "Job already exists in the database."}
    db = SessionLocal()
    try:
        new_job = ProcessedJob(url=job_url)
        db.add(new_job)
        db.commit()
        print(f"Successfully added new job: {job_url}")
    finally:
        db.close()