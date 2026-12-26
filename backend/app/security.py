import os
from datetime import datetime, timedelta
from dotenv import load_dotenv
from jose import jwt, JWTError
from passlib.context import CryptContext

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY:
    raise RuntimeError("SECRET_KEY est absente du fichier .env")
ALGORITHM = "HS256"
DUREE_TOKEN_MINUTES = 480

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hasher_mot_de_passe(mot_de_passe: str) -> str:
    return pwd_context.hash(mot_de_passe)


def verifier_mot_de_passe(mot_de_passe: str, hash_stocke: str) -> bool:
    return pwd_context.verify(mot_de_passe, hash_stocke)


def creer_token(user_id: int) -> str:
    expiration = datetime.utcnow() + timedelta(minutes=DUREE_TOKEN_MINUTES)
    donnees = {"sub": str(user_id), "exp": expiration}
    return jwt.encode(donnees, SECRET_KEY, algorithm=ALGORITHM)


def lire_token(token: str) -> int | None:
    try:
        donnees = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return int(donnees["sub"])
    except (JWTError, KeyError, ValueError):
        return None