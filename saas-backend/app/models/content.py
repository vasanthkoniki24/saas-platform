from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from app.db.database import Base

class Content(Base):
    __tablename__ = "contents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String)
    content = Column(String)  # URL or text
    is_premium = Column(Boolean, default=False)

    creator_id = Column(Integer, ForeignKey("users.id"))