from sqlalchemy.orm import Session
from source.models.profile import Profile
from source.schemas.user import UserRequest

def get_profile(db: Session, user_id: str):
    return db.query(Profile).filter(Profile.user_id == user_id).first()

def create_profile(db: Session, data: UserRequest):
    try:
        obj = Profile(**data.model_dump())
        db.add(obj); db.commit(); db.refresh(obj)
        return obj
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise
    
def update_profile(db: Session, user_id: str, data: UserRequest):
    try:
        obj = db.query(Profile).filter(Profile.user_id == user_id).first()
        obj.nama = data.nama
        obj.jenis_kelamin = data.jenis_kelamin
        obj.umur = data.umur
        obj.noip = data.noip
        obj.tanggal = data.tanggal
        obj.whatsapp = data.whatsapp
        obj.nama_orangtua = data.nama_orangtua
        obj.prodi = data.prodi
        obj.semester = data.semester
        obj.asuransi = data.asuransi
        db.commit()
        return obj
    except Exception as e:
        db.rollback()
        print(f"Error: {e}")
        raise