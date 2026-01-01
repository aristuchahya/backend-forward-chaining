from source.database.db import Base
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from cuid2 import cuid_wrapper, Cuid

cuid : Cuid = Cuid(length=10)
class Profile(Base):
    __tablename__ = "profile"
    id = Column(String, primary_key=True, default=lambda: cuid.generate())
    nama = Column(String, nullable=True)
    jenis_kelamin = Column(String, nullable=True)
    umur = Column(Integer, nullable=True)
    noip = Column(String, nullable=True)
    tanggal = Column(DateTime, nullable=True)
    whatsapp = Column(String, nullable=True) 
    nama_orangtua = Column(String, nullable=True)
    prodi = Column(String, nullable=True)
    semester = Column(String, nullable=True)
    asuransi = Column(String, nullable=True)
    
    user_id = Column(String, ForeignKey("users.id"))
    users = relationship("Users", back_populates="profile")