from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, status
from sqlalchemy.orm import Session
from source.database.db import get_db
from source.services.forward_chaining import ForwardChaining
from source.services.service_admin import ServiceAdmin
from source.schemas.schemas import DiagnosisRequest, LatestDiagnosis

router = APIRouter(
    prefix="/diagnosis",
    tags=["Diagnosis"]
)

@router.post("/get_diagnosis")
def diagnosis(payload: DiagnosisRequest, db: Session = Depends(get_db)):
    service = ForwardChaining()
    return service.get_diagnosis(db, payload)

@router.get("/get_statements")
def statements(db: Session = Depends(get_db)):
    service = ServiceAdmin()
    return service.get_all_statements(db)

@router.get("/get_answers")
def answers(db: Session = Depends(get_db)):
    service = ServiceAdmin()
    return service.get_all_answers(db)

@router.get("/get_symptoms")
def symptoms(db: Session = Depends(get_db)):
    service = ServiceAdmin()
    return service.get_all_symptoms(db)

@router.get("/get_diseases")
def diseases(db: Session = Depends(get_db)):
    service = ServiceAdmin()
    return service.get_all_diseases(db)

@router.delete("/delete_disease/{code}")
def delete_disease(code: str, db: Session = Depends(get_db)):
    service = ServiceAdmin()
    return service.delete_disease(db, code)

@router.get("/get_result/{user_id}")
def result(user_id: str, db: Session = Depends(get_db)):
    service = ForwardChaining()
    return service.get_latest_diagnosis(db, user_id)

@router.get("/get_all_result", response_model=list[LatestDiagnosis])
def all_result(db: Session = Depends(get_db)):
    service = ForwardChaining()
    return service.get_all_diagnosis(db)


