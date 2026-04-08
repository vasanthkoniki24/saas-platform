from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.models.content import Content
from app.models.subscription import Subscription
from app.schemas.content_schemas import ContentCreate, ContentUpdate
from app.api.deps.deps import get_db, get_current_user, require_role
from app.api.deps.access_control import get_all_content_access
from datetime import datetime

router = APIRouter(prefix="/content", tags=["Content"])


@router.post("/")
def create_content(
    data: ContentCreate,
    db: Session = Depends(get_db),
    user = Depends(require_role("creator"))
):
    new_content = Content(
        title=data.title,
        description=data.description,
        content=data.content,
        is_premium=data.is_premium,
        creator_id=user.id
    )

    db.add(new_content)
    db.commit()
    db.refresh(new_content)

    return new_content



@router.get("/")
def get_all_content(
    data = Depends(get_all_content_access)
):
    return data


@router.get("/{content_id}")
def get_content(
    content_id: int,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    content = db.query(Content).filter(Content.id == content_id).first()

    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    #Check subscription for premium content
    subscription = db.query(Subscription).filter(
        Subscription.user_id == user.id,
        Subscription.creator_id == content.creator_id,
        Subscription.status == "active",
        Subscription.expiry_date > datetime.utcnow()
        ).first()

    if content.is_premium and not subscription:
        raise HTTPException(status_code=403, detail="Subscribe to access")

    return content


@router.put("/{content_id}")
def update_content(
    content_id: int,
    data: ContentUpdate,
    db: Session = Depends(get_db),
    user = Depends(require_role("creator"))
):
    content = db.query(Content).filter(Content.id == content_id).first()

    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    if content.creator_id != user.id:
        raise HTTPException(status_code=403, detail="Not your content")

    for key, value in data.dict(exclude_unset=True).items():
        setattr(content, key, value)

    db.commit()
    db.refresh(content)

    return content 


@router.delete("/{content_id}")
def delete_content(
    content_id: int,
    db: Session = Depends(get_db),
    user = Depends(require_role("creator"))
):
    content = db.query(Content).filter(Content.id == content_id).first()

    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    if content.creator_id != user.id:
        raise HTTPException(status_code=403, detail="Not your content")

    db.delete(content)
    db.commit()

    return {"message": "Content deleted"}