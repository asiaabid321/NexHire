from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    nom: str
    email: EmailStr
    mot_de_passe: str
    entreprise: str | None = None


class UserOut(BaseModel):
    id: int
    nom: str
    email: EmailStr
    entreprise: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"