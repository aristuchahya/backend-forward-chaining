from pydantic import BaseModel
from typing import List, Dict
from datetime import datetime


class AnswerInput(BaseModel):
    statement_id: str
    score: float

class DiagnosisRequest(BaseModel):
    user_id: str
    answers: Dict[str, str]

class DiseaseScore(BaseModel):
    disease_code: str
    disease_name: str
    score: float
    level: str
    solution: str

class DiagnosisResponse(BaseModel):
    user_id: str
    ranking: List[DiseaseScore]
    best_match: DiseaseScore

class DiagnosisLatestResponse(BaseModel):
    id: str
    created_at: datetime
    disease_code: str
    disease_name: str
    score: float
    level: str
    solution: str

class UserInfo(BaseModel):
    id: str
    name: str

class LatestDiagnosis(BaseModel):
    user: UserInfo
    diagnosis: DiseaseScore


# ===== STATEMENT =====
class AnswerOptionCreate(BaseModel):
    label: str
    score: float

class StatementCreate(BaseModel):
    code: str
    text: str
    answers: List[AnswerOptionCreate]  # wajib 5

# ===== SYMPTOM =====
class SymptomCreate(BaseModel):
    code: str
    name: str

# ===== STATEMENT → SYMPTOM =====
class StatementSymptomCreate(BaseModel):
    statement_id: str
    symptom_id: str
    threshold: float

# ===== DISEASE =====
class DiseaseCreate(BaseModel):
    code: str
    name: str
    solution: str

# ===== RULE =====
class RuleConditionCreate(BaseModel):
    symptom_id: str
    min_score: float

class RuleCreate(BaseModel):
    disease_id: str
    conditions: List[RuleConditionCreate]
