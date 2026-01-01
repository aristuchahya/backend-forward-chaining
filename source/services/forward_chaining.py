from source.models.models import (
    AnswerOption,
    Statement,
    StatementSymptomMap,
    Symptom,
    MentalDisease,
    RuleCondition,
    UserAnswers,
    DiagnosisResult,
    DiagnosisDetail,
    Rule
)
from source.models.user import Users
from source.models.profile import Profile
from sqlalchemy.orm import Session, joinedload
from source.schemas.schemas import DiagnosisRequest, DiagnosisResponse
from fastapi import HTTPException
from sqlalchemy import func, and_

class ForwardChaining:
    def __init__(self):
        pass

    
    def level(self, score: float) -> str:
        if score >= 0.75:
            return "Tinggi"
        if score >= 0.5:
            return "Sedang"
        return "Rendah"

    
    def get_diagnosis(self, db: Session, payload: DiagnosisRequest):

        statement_map = {s.code: s for s in db.query(Statement).all()}
        answer_map = {a.id: a for a in db.query(AnswerOption).all()}

        statement_score = {}

        for stmt_code, answer_id in payload.answers.items():
            if stmt_code not in statement_map:
                raise HTTPException(400, f"Statement {stmt_code} not found")

            if answer_id not in answer_map:
                raise HTTPException(400, f"Answer {answer_id} not found")

            answer = answer_map[answer_id]

            db.add(UserAnswers(
                user_id=payload.user_id,
                statement_id=statement_map[stmt_code].id,
                score=answer.score
            ))

            statement_score[stmt_code] = answer.score

        db.commit()

        symptom_scores = {}

        mappings = (
            db.query(StatementSymptomMap)
            .join(Statement)
            .join(Symptom)
            .all()
        )

        for m in mappings:
            stmt_code = m.statement.code
            if stmt_code not in statement_score:
                continue

            weighted = statement_score[stmt_code] * m.threshold
            sym_code = m.symptom.code

            symptom_scores[sym_code] = symptom_scores.get(sym_code, 0) + weighted

        # =======================
        # HITUNG DIAGNOSIS
        # =======================
        diseases = (
            db.query(MentalDisease)
            .options(
                joinedload(MentalDisease.rules)
                .joinedload(Rule.conditions)
                .joinedload(RuleCondition.symptom)
            )
            .all()
        )

        disease_map = {d.code: d for d in diseases}
        results = []

        for disease in diseases:
            total = 0
            hit = 0

            for rule in disease.rules:
                for cond in rule.conditions:
                    sym_code = cond.symptom.code
                    min_score = cond.min_score

                    if sym_code in symptom_scores:
                        val = symptom_scores[sym_code]
                        total += min(val / min_score, 1)
                        hit += 1

            score = total / hit if hit > 0 else 0

            results.append({
                "disease_code": disease.code,
                "disease_name": disease.name,
                "score": round(score, 4),
                "level": self.level(score),
                "solution": disease.solution
            })

        results.sort(key=lambda x: x["score"], reverse=True)
        best = results[0]

        # =======================
        # SIMPAN HASIL
        # =======================
        diagnosis = DiagnosisResult(
            user_id=payload.user_id,
            best_disease_id=disease_map[best["disease_code"]].id,
            best_score=best["score"],
            best_level=best["level"]
        )

        db.add(diagnosis)
        db.flush()

        for r in results:
            db.add(DiagnosisDetail(
                diagnosis_id=diagnosis.id,
                disease_id=disease_map[r["disease_code"]].id,
                score=r["score"],
                level=r["level"]
            ))

        db.commit()

        return DiagnosisResponse(
            user_id=payload.user_id,
            ranking=results,
            best_match=best
        )
    

    def get_latest_diagnosis(self, db: Session, user_id: str):
        try:
            diagnosis = (
                db.query(DiagnosisResult)
                .filter(DiagnosisResult.user_id == user_id)
                .order_by(DiagnosisResult.id.desc())
                .first()
            )

            if not diagnosis:
                raise HTTPException(404, "Diagnosis not found")
            
            ranking = []

            for d in diagnosis.diagnosis_details:
                ranking.append({
                    "disease_code": d.disease.code,
                    "disease_name": d.disease.name,
                    "score": round(d.score, 4),
                    "level": d.level,
                    "solution": d.disease.solution
                })
            
            ranking.sort(key=lambda x: x["score"], reverse=True)

            best = {
                "disease_code": diagnosis.best_disease.code,
                "disease_name": diagnosis.best_disease.name,
                "score": diagnosis.best_score,
                "level": diagnosis.best_level,
                "solution": diagnosis.best_disease.solution
            }

            return DiagnosisResponse(
                user_id=user_id,
                ranking=ranking,
                best_match=best
            )
        except Exception as e:
            db.rollback()
            print(f"Error get latest diagnosis: {e}")
            raise
    
    def get_all_diagnosis(self, db: Session):
        try:
            subquery = (
                db.query(DiagnosisResult.user_id,
                func.max(DiagnosisResult.created_at).label("latest")
                )
                .group_by(DiagnosisResult.user_id)
                .subquery()
            )

            results = (
                db.query(DiagnosisResult)
                .join(
                    subquery,
                    and_(
                        DiagnosisResult.user_id == subquery.c.user_id,
                        DiagnosisResult.created_at == subquery.c.latest
                    )
                )
                .join(MentalDisease, DiagnosisResult.best_disease_id == MentalDisease.id)
                .join(Users, DiagnosisResult.user_id == Users.id)
                .join(Profile, Profile.user_id == Users.id)
                .order_by(DiagnosisResult.created_at.desc())
                .all()
            )

            response = []

            for d in results:
                response.append({
                    "user": {
                        "id": d.user.id,
                        "name": d.user.profile.nama
                    },
                    "diagnosis": {
                        "id": d.id,
                        "created_at": d.created_at,
                        "disease_code": d.best_disease.code,
                        "disease_name": d.best_disease.name,
                        "score": d.best_score,
                        "level": d.best_level,
                        "solution": d.best_disease.solution
                    }
                })

            return response
        except Exception as e:
            db.rollback()
            print(f"Error get all diagnosis: {e}")
            raise






