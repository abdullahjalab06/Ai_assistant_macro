import os
from datetime import datetime

from dotenv import load_dotenv
from pgvector.sqlalchemy import Vector
from sqlalchemy import (Column, DateTime, ForeignKey, Integer, Sequence, String, Text,
                        create_engine, text)
from sqlalchemy.orm import declarative_base, sessionmaker

from db.companycodegeneretor import generate_company_code

load_dotenv(override=True)

engine = create_engine(os.environ["DATABASE_URL"], pool_pre_ping=True)
Session = sessionmaker(bind=engine)
base = declarative_base()


class Companies(base):
    __tablename__ = "companies"

    id = Column(Integer, Sequence("companies_id_seq"), primary_key=True)
    name = Column(String(50))
    business_type = Column(String(50))
    email = Column(String)
    contactnumber = Column(String(20))
    companycode = Column(String(20), unique=True, default=generate_company_code)
    registerd_at = Column(DateTime, default=datetime.now)


class CompaniesData(base):
    """الملف الكامل."""
    __tablename__ = "companies_data"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    file_name = Column(String(255))
    file_type = Column(String(50))
    file_path = Column(String(500))
    content = Column(Text)
    uploaded_at = Column(DateTime, default=datetime.now)


class Chunk(base):
    """قطع الملف مع متجهاتها. CASCADE: إذا انحذف الملف، بتنحذف قطعه لحالها."""
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True)
    company_id = Column(Integer, ForeignKey("companies.id"), index=True)
    file_id = Column(Integer, ForeignKey("companies_data.id", ondelete="CASCADE"), index=True)
    content = Column(Text)
    embedding = Column(Vector(3072))


def create_tables():
    with engine.begin() as connection:
        connection.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
    base.metadata.create_all(engine)
