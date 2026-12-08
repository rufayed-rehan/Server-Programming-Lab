
from sqlmodel import SQLModel, Field

# User table
class User(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    email: str = Field(index=True, unique=True)
    password_hash: str
    role: str


# Issue table
class Issue(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    title: str
    description: str
    category: str
    location: str

    status: str = "Reported"

    reporter_id: int = Field(foreign_key="user.id")

# Comment table
class Comment(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)

    body: str
    issue_id: int = Field(foreign_key="issue.id")
    author_id: int = Field(foreign_key="user.id")
