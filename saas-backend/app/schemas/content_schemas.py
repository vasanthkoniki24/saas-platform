from pydantic import BaseModel

class ContentCreate(BaseModel):
    title: str
    description: str
    content: str
    is_premium: bool


class ContentUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    content: str | None = None
    is_premium: bool | None = None


class ContentOut(BaseModel):
    id: int
    title: str
    description: str
    content: str
    is_premium: bool
    creator_id: int

    class Config:
        from_attributes = True