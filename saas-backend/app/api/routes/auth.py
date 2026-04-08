from fastapi import APIRouter, Depends, HTTPException, Request
from app.core.limiter import limiter
from sqlalchemy.orm import Session
from app.schemas.user_schemas import UserCreate, UserLogin
from app.models.user import User
from app.api.deps.deps import get_db, get_current_user
from app.core.security import hash_password, verify_password, create_access_token
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

router = APIRouter(prefix="/auth", tags=["Auth"])


# REGISTER
@router.post("/register")
@limiter.limit("5/minute")
def register(request: Request, user: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user.email).first()

    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")
    
    # block admin role
    if user.role == "admin":
        raise HTTPException(status_code=403, detail="Admin cannot be assigned")
    
    assigned_role = "subscriber"

    new_user = User(
        name=user.name,
        email=user.email,

        password=hash_password(user.password),
        role=assigned_role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully"}


# LOGIN
@router.post("/login")
@limiter.limit("5/minute")
def login(request: Request, user: UserLogin, db: Session = Depends(get_db)):
    db_user = db.query(User).filter(User.email == user.email).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid password")

    token = create_access_token({"user_id": db_user.id})

    return {"access_token": token}


# GET CURRENT USER
@router.get("/me")
def get_me(user=Depends(get_current_user)):
    return user