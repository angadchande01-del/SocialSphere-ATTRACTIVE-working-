from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, Field

class UserSignup(BaseModel):
    username: str = Field(min_length=3, max_length=40)
    email: EmailStr
    password: str = Field(min_length=6, max_length=128)
    full_name: str | None = None

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=40)
    full_name: str | None = None
    email: EmailStr | None = None
    bio: str | None = None
    phone: str | None = None
    location: str | None = None
    website: str | None = None

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    email: EmailStr
    full_name: str | None
    bio: str | None
    phone: str | None
    location: str | None
    website: str | None
    profile_image: str | None
    created_at: datetime

class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=1000)

class CommentOut(BaseModel):
    id: int
    text: str
    created_at: datetime
    user_id: int
    username: str
    profile_image: str | None = None

class PostOut(BaseModel):
    id: int
    caption: str
    image: str | None
    created_at: datetime
    user_id: int
    username: str
    profile_image: str | None
    likes_count: int
    comments_count: int
    liked_by_me: bool = False
    bookmarked_by_me: bool = False
