from pydantic import BaseModel

class SubscriptionOut(BaseModel):
    user_id: int
    creator_id: int
    status: str

    class Config:
        from_attributes = True