
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# Authentication schemas
class UserCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserPublic(BaseModel):
    id: int
    email: str
    role: str


class Token(BaseModel):
    access_token: str
    token_type: str


# CivicFix Schemas
class IssueCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str
    description: str
    category: str
    location: str


class IssueStatusUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["Reported", "In Progress", "Resolved"]


class CommentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    body: str
