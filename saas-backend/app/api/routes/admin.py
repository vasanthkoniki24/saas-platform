from fastapi import APIRouter, Depends, HTTPException
from app.api.deps.deps import get_db, require_role

# from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta

# from app.api.deps import get_db, require_role
from app.models.user import User
from app.models.content import Content
from app.models.subscription import Subscription

router = APIRouter(prefix="/admin",tags=["Admin"])

@router.get("/admin-only")
def admin_route(user=Depends(require_role("admin"))):
    return {"message": "Welcome Admin"}


@router.get("/analytics/summary")
def admin_summary(
    db: Session = Depends(get_db),
    user = Depends(require_role("admin"))
):
    total_users = db.query(User).count()

    active_subs = db.query(Subscription).filter(
        Subscription.status == "active",
        Subscription.expiry_date > datetime.utcnow()
    ).count()

    total_content = db.query(Content).count()

    revenue = active_subs * 50  # basic

    return {
        "total_users": total_users,
        "active_subscriptions": active_subs,
        "total_content": total_content,
        "total_revenue": revenue
    } 


@router.get("/analytics/revenue")
def revenue_analytics(
    db: Session = Depends(get_db),
    user = Depends(require_role("admin"))
):
    subs = db.query(Subscription).all()

    return [
        {
            "date": s.start_date,
            "amount": 50
        }
        for s in subs
    ]



@router.get("/analytics/users")
def user_analytics(
    db: Session = Depends(get_db),
    user = Depends(require_role("admin"))
):
    creators = db.query(User).filter(User.role == "creator").count()
    subscribers = db.query(User).filter(User.role == "subscriber").count()

    return {
        "creators": creators,
        "subscribers": subscribers
    }



@router.get("/analytics/subscriptions")
def subscription_analytics(
    db: Session = Depends(get_db),
    user = Depends(require_role("admin"))
):
    active = db.query(Subscription).filter(
        Subscription.status == "active"
    ).count()

    expired = db.query(Subscription).filter(
        Subscription.expiry_date < datetime.utcnow()
    ).count()

    return {
        "active": active,
        "expired": expired
    } 



@router.get("/users")
def get_users(
    db: Session = Depends(get_db),
    user = Depends(require_role("admin"))
):
    users = db.query(User).all()
    return users 


@router.patch("/users/{user_id}/block")
def block_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = not user.is_active

    db.commit()

    return {"message": "User status updated", "is_active": user.is_active} 



@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"message": "User deleted"} 



@router.get("/content")
def get_all_content(
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    return db.query(Content).all() 



@router.delete("/content/{content_id}")
def delete_content(
    content_id: int,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    content = db.query(Content).filter(Content.id == content_id).first()

    if not content:
        raise HTTPException(status_code=404, detail="Content not found")

    db.delete(content)
    db.commit()

    return {"message": "Content removed"} 



@router.get("/subscriptions")
def all_subscriptions(
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    subs = db.query(Subscription).all()

    return [
        {
            "user_id": s.user_id,
            "creator_id": s.creator_id,
            "status": s.status,
            "expiry_date": s.expiry_date
        }
        for s in subs
    ]



@router.patch("/users/{user_id}/make-creator")
def make_creator(
    user_id: int,
    db: Session = Depends(get_db),
    admin = Depends(require_role("admin"))
):
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.role = "creator"
    db.commit()

    return {"message": "User promoted to creator"}



@router.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    users = db.query(User).count()
    subscriptions = db.query(Subscription).count()

    return {
        "users": users,
        "subscriptions": subscriptions,
        "revenue": subscriptions * 499,
        "growth": 20
    }