from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, status
from sqlalchemy.orm import Session
from source.database.db import get_db
from source.services.service_admin import ServiceAdmin
from source.schemas import schemas

router = APIRouter(
    prefix="/admin",
    tags=["Admin"]
)

@router.post("/create_statements")
def add_statements(payload:schemas.StatementCreate, db: Session = Depends(get_db)):
    serviceAdmin = ServiceAdmin()
    return serviceAdmin.create_statements(db, payload)

@router.post("/create_symptoms")
def add_symptoms(payload:schemas.SymptomCreate, db: Session = Depends(get_db)):
    serviceAdmin = ServiceAdmin()
    return serviceAdmin.create_symptom(db, payload)

@router.post("/statement_mapping")
def add_mapping(payload:schemas.StatementSymptomCreate, db: Session = Depends(get_db)):
    serviceAdmin = ServiceAdmin()
    return serviceAdmin.map_statement_symptom(db, payload)

@router.post("/create_disease")
def add_disease(payload:schemas.DiseaseCreate, db: Session = Depends(get_db)):
    serviceAdmin = ServiceAdmin()
    return serviceAdmin.create_disease(db, payload)

@router.post("/create_rule")
def add_rule(payload:schemas.RuleCreate, db: Session = Depends(get_db)):
    serviceAdmin = ServiceAdmin()
    return serviceAdmin.create_rule(db, payload)

@router.post("/import_excel")
def add_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    serviceAdmin = ServiceAdmin()
    serviceAdmin.import_excel(db, file)
    return {"message": "Excel imported successfully"}

