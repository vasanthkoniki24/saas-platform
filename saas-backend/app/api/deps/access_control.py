from fastapi import Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from fastapi.security import HTTPAuthorizationCredentials
from jose import jwt, JWTError
import os
from dotenv import load_dotenv

from app.api.deps.deps import get_db, get_current_user, security
from app.models.subscription import Subscription
from app.models.content import Content
from app.models.user import User

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")


# optional user(Public access support)
def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
):
    if not credentials:
        return None

    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("user_id")

        return db.query(User).filter(User.id == user_id).first()

    except JWTError:
        return None



# single content access (/{id})
def check_content_access(
    content_id: int,
    db: Session = Depends(get_db),
    user = Depends(get_optional_user)
):
    content = db.query(Content).filter(Content.id == content_id).first()

    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    if not content.is_premium:
        return content


    if not user:
        raise HTTPException(status_code=401,detail="Login required")
    
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user.id,
        Subscription.creator_id == content.creator_id,
        Subscription.status == "active",
        Subscription.expiry_date > datetime.utcnow()
    ).first()

    if not subscription:
        raise HTTPException(status_code=403, detail="Content locked. Subscribe to access")

    return content


# get all content (lock premium)
def get_all_content_access(
    search: str = "",
    is_premium: bool | None = None,
    skip: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    user = Depends(get_optional_user)
):
    query = db.query(Content)

    # 🔍 Search
    if search:
        query = query.filter(Content.title.ilike(f"%{search}%"))

    # 🎯 Filter
    if is_premium is not None:
        query = query.filter(Content.is_premium == is_premium)

    contents = query.offset(skip).limit(limit).all()

    result = []

    for c in contents:
        locked = False

        # 🔒 Premium logic
        if c.is_premium:
            if not user:
                locked = True
            else:
                subscription = db.query(Subscription).filter(
                    Subscription.user_id == user.id,
                    Subscription.creator_id == c.creator_id,
                    Subscription.status == "active",
                    Subscription.expiry_date > datetime.utcnow()
                ).first()

                if not subscription:
                    locked = True

        result.append({
            "id": c.id,
            "title": c.title,
            "description": c.description,
            "content": None if locked else c.content,
            "is_premium": c.is_premium,
            "locked": locked,
            "creator_id": c.creator_id
        })

    return result