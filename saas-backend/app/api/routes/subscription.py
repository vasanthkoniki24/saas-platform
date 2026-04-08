from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
import stripe
import os
from datetime import datetime, timedelta
from pydantic import BaseModel

from app.api.deps.deps import get_db, get_current_user
from app.models.subscription import Subscription
from app.core.stripe_config import stripe

from app.core.email import send_email

router = APIRouter(prefix="/subscriptions", tags=["Subscriptions"])


class CheckoutRequest(BaseModel):
    creator_id: int


@router.post("/create-checkout-session")
def create_session(
    data: CheckoutRequest,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    try:
        creator_id = data.creator_id

        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            mode="subscription",
            line_items=[{
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": f"Subscription to creator {creator_id}"
                    },
                    "unit_amount": 500,  # $50
                    "recurring": {"interval": "month"}
                },
                "quantity": 1,
            }],
            success_url="http://localhost:3000/success",
            cancel_url="http://localhost:3000/cancel",
            metadata={
                "user_id": str(user.id),
                "creator_id": str(creator_id)
            }
        )

        return {"checkout_url": session.url}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    print("WEBHOOK HIT")
    sig_header = request.headers.get("stripe-signature")
    endpoint_secret = os.getenv("STRIPE_WEBHOOK_SECRET")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )

    except Exception:
        raise HTTPException(status_code=400, detail="Webhook error")

    # ✅ Payment success
    if event["type"] == "checkout.session.completed":
        print("PAYMENT SUCCESS")
        session = event["data"]["object"]

        user_id = int(session["metadata"]["user_id"])
        creator_id = int(session["metadata"]["creator_id"])

        send_email(
            to="vasanthkoniki20@gmail.com",  # later replace with real email
            subject="Subscription Activated",
            body="Your subscription is now active"
        )
        
        subscription = Subscription(
            user_id=user_id,
            creator_id=creator_id,
            status="active",
            stripe_session_id=session["id"],
            start_date=datetime.utcnow(),
            expiry_date=datetime.utcnow() + timedelta(days=30)
        )

        db.add(subscription)
        db.commit()

    return {"status": "success"}



@router.get("/status")
def check_status(
    creator_id: int,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    sub = db.query(Subscription).filter(
        Subscription.user_id == user.id,
        Subscription.creator_id == creator_id,
        Subscription.status == "active"
    ).first()

    if not sub:
        return {"status": "not_subscribed"}

    if sub.expiry_date < datetime.utcnow():
        return {"status": "expired"}

    return {"status": "active"}