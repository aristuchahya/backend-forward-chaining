from source.database.db import Base
from sqlalchemy import Column, Integer, String, ForeignKey, Float, DateTime
from sqlalchemy.orm import relationship
from cuid2 import cuid_wrapper, Cuid
from datetime import datetime

cuid : Cuid = Cuid(length=10)

class Statement(Base):
    __tablename__ = "statements"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    code = Column(String, unique=True)
    text = Column(String, nullable=True)

    answers = relationship("AnswerOption", back_populates="statement")
    symptoms = relationship(
        "StatementSymptomMap",
        back_populates="statement",
        cascade="all, delete-orphan"
    )
    user_answers = relationship("UserAnswers", back_populates="statement", cascade="all, delete-orphan")

class AnswerOption(Base):
    __tablename__ = "answer_options"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    statement_id = Column(String, ForeignKey("statements.id"))
    label = Column(String, nullable=True)
    score = Column(Float, nullable=True)

    statement = relationship("Statement", back_populates="answers")

class Symptom(Base):
    __tablename__ = "symptoms"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    code = Column(String, unique=True)
    name = Column(String, nullable=True)

    statements = relationship("StatementSymptomMap", back_populates="symptom")
    rule_conditions = relationship(
        "RuleCondition",
        back_populates="symptom"
    )

class StatementSymptomMap(Base):
    __tablename__ = "statement_symptom_map"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    statement_id = Column(String, ForeignKey("statements.id"))
    symptom_id = Column(String, ForeignKey("symptoms.id"))
    threshold = Column(Float)

    statement = relationship("Statement", back_populates="symptoms")
    symptom = relationship("Symptom", back_populates="statements")

class MentalDisease(Base):
    __tablename__ = "mental_diseases"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    code = Column(String, unique=True)
    name = Column(String)
    solution = Column(String)

    rules = relationship("Rule", back_populates="disease")
    diagnosis_details = relationship("DiagnosisDetail", back_populates="disease")
    diagnosis_results = relationship("DiagnosisResult", back_populates="best_disease")

class Rule(Base):
    __tablename__ = "rules"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    disease_id = Column(String, ForeignKey("mental_diseases.id"))

    disease = relationship("MentalDisease", back_populates="rules")
    conditions = relationship("RuleCondition", back_populates="rule")

class RuleCondition(Base):
    __tablename__ = "rule_conditions"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    rule_id = Column(String, ForeignKey("rules.id"))
    symptom_id = Column(String, ForeignKey("symptoms.id"))
    min_score = Column(Float)

    rule = relationship("Rule", back_populates="conditions")
    symptom = relationship("Symptom", back_populates="rule_conditions")

class UserAnswers(Base):
    __tablename__ = "user_answers"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    user_id = Column(String, ForeignKey("users.id"))
    statement_id = Column(String, ForeignKey("statements.id"))
    score = Column(Float)

    statement = relationship("Statement", back_populates="user_answers")
    user = relationship("Users", back_populates="user_answers")

class DiagnosisResult(Base):
    __tablename__ = "diagnosis_results"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    user_id = Column(String, ForeignKey("users.id"))
    best_disease_id = Column(String, ForeignKey("mental_diseases.id"))
    best_score = Column(Float)
    best_level = Column(String)
    created_at = Column(DateTime, nullable=True, default=datetime.now())

    best_disease = relationship("MentalDisease", back_populates="diagnosis_results")
    user = relationship("Users", back_populates="diagnosis_results")
    diagnosis_details = relationship("DiagnosisDetail", back_populates="diagnosis", cascade="all, delete-orphan")


class DiagnosisDetail(Base):
    __tablename__ = "diagnosis_details"

    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    diagnosis_id = Column(String, ForeignKey("diagnosis_results.id"))
    disease_id = Column(String, ForeignKey("mental_diseases.id"))
    score = Column(Float)
    level = Column(String)

    diagnosis = relationship("DiagnosisResult", back_populates="diagnosis_details")
    disease = relationship("MentalDisease", back_populates="diagnosis_details")
    


