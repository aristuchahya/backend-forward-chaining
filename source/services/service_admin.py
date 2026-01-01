from sqlalchemy.orm import Session
from source.models import models
import pandas as pd
from fastapi import File, UploadFile, HTTPException

class ServiceAdmin:
    def __init__(self):
        pass

    def create_statements(self, db: Session, payload):
        try:
            statement = models.Statement(
                code = payload.code,
                text = payload.text,
            )
            db.add(statement)
            db.flush()

            for ans in payload.answers:
                db.add(models.AnswerOption(
                    statement_id=statement.id,
                    label=ans.label,
                    score=ans.score
                ))

            db.commit()
            return statement
        except Exception as e:
            db.rollback()
            print(f"Error: {e}")
            raise
    
    def get_all_statements(self, db: Session):
        try:
            return db.query(models.Statement).all()
        except Exception as e:
            db.rollback()
            print(f"Error get all statements: {e}")
            raise
    
    def get_all_answers(self, db: Session):
        try:
            return db.query(models.AnswerOption).all()
        except Exception as e:
            db.rollback()
            print(f"Error get all answers: {e}")
            raise
    
    def get_all_symptoms(self, db: Session):
        try:
            return db.query(models.Symptom).all()
        except Exception as e:
            db.rollback()
            print(f"Error get all symptoms: {e}")
            raise
    
    def get_all_diseases(self, db: Session):
        try:
            return db.query(models.MentalDisease).all()
        except Exception as e:
            db.rollback()
            print(f"Error get all diseases: {e}")
            raise
    
    def delete_disease(self, db: Session, code: str):
        try:
            db.query(models.MentalDisease).filter(models.MentalDisease.code == code).delete()
            db.commit()
        except Exception as e:
            db.rollback()
            print(f"Error delete disease: {e}")
            raise
    
    def get_statement_mapping(self, db: Session):
        try:
            return db.query(models.StatementSymptomMap).all()
        except Exception as e:
            db.rollback()
            print(f"Error get statement mapping: {e}")
            raise
    
    def create_symptom(self, db: Session, payload):
        try:
            symptom = models.Symptom(
                code=payload.code,
                name=payload.name
            )
            db.add(symptom)
            db.commit()
            return symptom
        except Exception as e:
            db.rollback()
            print(f"Error create symptom: {e}")
            raise


    
    def map_statement_symptom(self, db: Session, payload):
        try:
            mapping = models.StatementSymptomMap(
                statement_id=payload.statement_id,
                symptom_id=payload.symptom_id,
                threshold=payload.threshold
            )
            db.add(mapping)
            db.commit()
            return mapping
        except Exception as e:
            db.rollback()
            print(f"Error map statement symptom: {e}")
            raise


    
    def create_disease(db: Session, payload):
        try:
            disease = models.MentalDisease(
                code=payload.code,
                name=payload.name,
                solution=payload.solution
            )
            db.add(disease)
            db.commit()
            return disease
        except Exception as e:
            db.rollback()
            print(f"Error create disease: {e}")
            raise


    
    def create_rule(db: Session, payload):
        try:
            rule = models.Rule(disease_id=payload.disease_id)
            db.add(rule)
            db.flush()

            for cond in payload.conditions:
                db.add(models.RuleCondition(
                    rule_id=rule.id,
                    symptom_id=cond.symptom_id,
                    min_score=cond.min_score
                ))

            db.commit()
            return rule
        except Exception as e:
            db.rollback()
            print(f"Error create rule: {e}")
            raise
    
    def import_excel(self, db: Session, file: UploadFile):
        try:
            excel = pd.ExcelFile(file.file)
        except Exception as e:
            raise HTTPException(400, "File harus berformat excel")
        
        df_statements = excel.parse("statements")
        statement_map = {}
        required_statements = {"code", "text"}
        if not required_statements.issubset(df_statements.columns):
            raise HTTPException(400, "Sheet statements harus memiliki kolom code dan text")
        
        for _, row in df_statements.iterrows():
            stmt = models.Statement(code=row["code"], text=row["text"])
            db.add(stmt)
            db.flush()
            statement_map[row["code"]] = stmt.id

        df_answers = excel.parse("answers_option")
        
        required_answers = {"statement_code", "label", "score"}
        if not required_answers.issubset(df_answers.columns):
            raise HTTPException(400, "Sheet answers harus memiliki kolom code, label dan score")

        for _, row in df_answers.iterrows():
            db.add(models.AnswerOption(
                statement_id=statement_map[row["statement_code"]],
                label=row["label"],
                score=row["score"]
            ))
        
        df_symptoms = excel.parse("symptoms")
        symptoms_map = {}
        required_symptoms = {"code", "name"}
        if not required_symptoms.issubset(df_symptoms.columns):
            raise HTTPException(400, "Sheet symptoms harus memiliki kolom code dan name")
        
        for _, row in df_symptoms.iterrows():
            sym = models.Symptom(code=row["code"], name=row["name"])
            db.add(sym)
            db.flush()
            symptoms_map[row["code"]] = sym.id

        df_maps = excel.parse("statement_symptom_map")

        for _, row in df_maps.iterrows():
            db.add(models.StatementSymptomMap(
                statement_id=statement_map[row["statement_code"]],
                symptom_id=symptoms_map[row["symptom_code"]],
                threshold=row["threshold"]
            ))

        
        df_diseases = excel.parse("diseases")
        disease_map = {}

        for _, row in df_diseases.iterrows():
            dis = models.MentalDisease(
                code=row["code"],
                name=row["name"],
                solution=row["solution"]
            )
            db.add(dis)
            db.flush()
            disease_map[row["code"]] = dis.id

        
        df_rules = excel.parse("rules")
        rule_map = {}

        for _, row in df_rules.iterrows():
            disease_id = disease_map[row["disease_code"]]

            if disease_id not in rule_map:
                rule = models.Rule(disease_id=disease_id)
                db.add(rule)
                db.flush()
                rule_map[disease_id] = rule.id

            db.add(models.RuleCondition(
                rule_id=rule_map[disease_id],
                symptom_id=symptoms_map[row["symptom_code"]],
                min_score=row["min_score"]
            ))

        db.commit()