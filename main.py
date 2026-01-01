from fastapi import FastAPI
from source.database.db import Base, engine
from fastapi.middleware.cors import CORSMiddleware
from source.models.user import Users
from source.models.profile import Profile
from source.models.models import MentalDisease, Statement, Symptom, AnswerOption, Rule, RuleCondition, StatementSymptomMap, UserAnswers, DiagnosisResult, DiagnosisDetail
from source.controllers import admin_controller, diagnosis, auth, user

app = FastAPI(
    title="Mental Health Disease Detection",
    description="API for Mental Health Disease Detection",
    version="1.0.0"
)

origins = [
    "http://localhost:5173",   
    "http://localhost:3000",  
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

routing = [admin_controller, diagnosis, auth, user]

for route in routing:
    app.include_router(route.router)