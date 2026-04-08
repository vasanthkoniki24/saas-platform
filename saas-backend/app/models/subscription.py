from sqlalchemy import Column, Integer, String, DateTime
from app.db.database import Base
from datetime import datetime

class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer)
    creator_id = Column(Integer)

    status = Column(String)  # active, inactive

    stripe_session_id = Column(String)
    stripe_payment_id = Column(String)

    start_date = Column(DateTime, default=datetime.utcnow)
    expiry_date = Column(DateTime)