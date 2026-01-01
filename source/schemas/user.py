from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class UserRequest(BaseModel):
    nama : str
    jenis_kelamin : str
    umur : int
    noip : str
    tanggal : datetime
    whatsapp : str
    nama_orangtua : Optional[str]
    prodi : Optional[str]
    semester : Optional[str]
    asuransi : Optional[str]

class UserCreateRequest(UserRequest):
    user_id: str

class UserResponse(UserRequest):
    id : str
    model_config = {
        "from_attributes": True
    }