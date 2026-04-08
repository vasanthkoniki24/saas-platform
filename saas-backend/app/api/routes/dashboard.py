from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.api.deps.deps import get_db, get_current_user, require_role
from app.models.content import Content
from app.models.subscription import Subscription 

from datetime import datetime



router = APIRouter(prefix="/dashboard", tags=["Dashboard"]) 


@router.get("/creator")
def creator_dashboard(
    db: Session = Depends(get_db),
    user = Depends(require_role("creator"))
):
    # 📊 Total Content
    content_count = db.query(Content).filter(
        Content.creator_id == user.id
    ).count()

    # 👥 Total Subscribers (active only)
    total_subscribers = db.query(Subscription).filter(
        Subscription.creator_id == user.id,
        Subscription.status == "active"
    ).count()

    # 💰 Total Revenue (assume $50 per subscription)
    revenue = total_subscribers * 50

    # 🕒 Recent Activity (last 5 subscriptions)
    recent = db.query(Subscription).filter(
        Subscription.creator_id == user.id
    ).order_by(Subscription.id.desc()).limit(5).all()

    return {
        "content_count": content_count,
        "total_subscribers": total_subscribers,
        "total_revenue": revenue,
        "recent_activity": [
            {
                "user_id": r.user_id,
                "status": r.status,
                "start_date": r.start_date
            }
            for r in recent
        ]
    }





@router.get("/user")
def user_dashboard(
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    # 📦 Active Subscriptions
    active_subs = db.query(Subscription).filter(
        Subscription.user_id == user.id,
        Subscription.status == "active",
        Subscription.expiry_date > datetime.utcnow()
    ).all()

    # 📚 Accessible Content
    creator_ids = [sub.creator_id for sub in active_subs]

    accessible_content = db.query(Content).filter(
        Content.creator_id.in_(creator_ids)
    ).all()

    # 💳 Billing History
    billing = db.query(Subscription).filter(
        Subscription.user_id == user.id
    ).all()

    return {
        "active_subscriptions": [
            {
                "creator_id": s.creator_id,
                "expiry_date": s.expiry_date
            }
            for s in active_subs
        ],
        "accessible_content": [
            {
                "id": c.id,
                "title": c.title,
                "is_premium": c.is_premium
            }
            for c in accessible_content
        ],
        "billing_history": [
            {
                "creator_id": b.creator_id,
                "status": b.status,
                "start_date": b.start_date
            }
            for b in billing
        ]
    }