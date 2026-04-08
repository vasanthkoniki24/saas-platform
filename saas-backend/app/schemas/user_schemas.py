from enum import Enum
from pydantic import BaseModel, EmailStr

class RoleEnum(str, Enum):
    admin = "admin"
    creator = "creator"
    subscriber = "subscriber"

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: RoleEnum

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class UserOut(BaseModel):
    id: int
    name: str
    email: str
    role: str

    class Config:
        from_attributes = True