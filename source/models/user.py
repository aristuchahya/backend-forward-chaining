from source.database.db import Base
from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship
from cuid2 import cuid_wrapper, Cuid

cuid : Cuid = Cuid(length=10)

class Users(Base):
    __tablename__ = "users"
    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    username = Column(String, nullable=False, unique=True)
    role = Column(String, nullable=True, default="user")
    password = Column(String, nullable=False)

    profile = relationship("Profile", back_populates="users", cascade="all, delete", uselist=False)
    user_answers = relationship("UserAnswers", back_populates="user")
    diagnosis_results = relationship("DiagnosisResult", back_populates="user")