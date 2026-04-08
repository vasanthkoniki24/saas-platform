from fastapi import APIRouter, Depends, HTTPException, Request
from slowapi.util import get_remote_address
from app.core.limiter import limiter
from sqlalchemy.orm import Session

from app.api.deps.deps import get_db, require_role, get_current_user
from app.models.comment import Comment
from app.models.content import Content
from app.schemas.comment_schema import CommentCreate

router = APIRouter(prefix="/content", tags=["Comments"]) 


@router.post("/{content_id}/comments")
@limiter.limit("5/minute")
def add_comment(
    request: Request,
    content_id: int,
    data: CommentCreate,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    content = db.query(Content).filter(Content.id == content_id).first()

    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    comment = Comment(
        content_id=content_id,
        user_id=user.id,
        text=data.text
    )

    db.add(comment)
    db.commit()
    db.refresh(comment)

    return comment 


@router.get("/{content_id}/comments")
def get_comments(
    content_id: int,
    db: Session = Depends(get_db)
):
    return db.query(Comment).filter(
        Comment.content_id == content_id
    ).order_by(Comment.created_at.desc()).all()