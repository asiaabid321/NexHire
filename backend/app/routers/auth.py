from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.deps import get_db, get_current_user
from app.models import User
from app.schemas import UserCreate, UserOut, UserUpdate, PasswordChange, Token
from app.security import hasher_mot_de_passe, verifier_mot_de_passe, creer_token

router = APIRouter(prefix="/auth", tags=["Authentification"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    data.email = data.email.lower()
    existe = db.scalar(select(User).where(User.email == data.email))
    if existe:
        raise HTTPException(status_code=400, detail="Cet email est déjà utilisé")

    user = User(
        nom=data.nom,
        email=data.email,
        mot_de_passe_hash=hasher_mot_de_passe(data.mot_de_passe),
        entreprise=data.entreprise,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    # le formulaire OAuth2 appelle le champ "username", on y met l'email
    user = db.scalar(select(User).where(User.email == form.username.strip().lower()))
    if not user or not verifier_mot_de_passe(form.password, user.mot_de_passe_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Email ou mot de passe incorrect")
    return Token(access_token=creer_token(user.id))


@router.get("/me", response_model=UserOut)
def profil(user: User = Depends(get_current_user)):
    return user

@router.put("/me", response_model=UserOut)
def modifier_profil(data: UserUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    user.nom = data.nom
    user.entreprise = data.entreprise
    db.commit()
    db.refresh(user)
    return user


@router.put("/password", status_code=204)
def changer_mot_de_passe(data: PasswordChange, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not verifier_mot_de_passe(data.ancien, user.mot_de_passe_hash):
        raise HTTPException(status_code=400, detail="Ancien mot de passe incorrect")
    user.mot_de_passe_hash = hasher_mot_de_passe(data.nouveau)
    db.commit()
