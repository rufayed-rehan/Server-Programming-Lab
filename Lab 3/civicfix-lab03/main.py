
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from database import create_db_and_tables, get_session

from models import User, Issue, Comment
from schemas import (
    UserCreate,
    UserPublic,
    Token,
    IssueCreate,
    IssueStatusUpdate,
    CommentCreate
)

from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)


# Default role configuration
DEFAULT_ROLE = os.environ["DEFAULT_ROLE"]

if DEFAULT_ROLE not in {"student", "resident"}:
    raise ValueError("Invalid default role")


# Create database tables when the application starts
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(lifespan=lifespan)


# REGISTER
@app.post("/register", response_model=UserPublic, status_code=201)
def register(
    data: UserCreate,
    session: Session = Depends(get_session)
):
    user = User(
        email=data.email.strip().lower(),
        password_hash=hash_password(data.password),
        role=DEFAULT_ROLE
    )

    session.add(user)

    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "Email already registered")

    session.refresh(user)

    return user


# LOGIN
@app.post("/login", response_model=Token)
def login(
    form: OAuth2PasswordRequestForm = Depends(),
    session: Session = Depends(get_session)
):
    email = form.username.strip().lower()

    user = session.exec(
        select(User).where(User.email == email)
    ).first()

    if user is None or not verify_password(
        form.password,
        user.password_hash
    ):
        raise HTTPException(
            401,
            "Invalid credentials",
            headers={"WWW-Authenticate": "Bearer"}
        )

    return {
        "access_token": create_access_token(user.id),
        "token_type": "bearer"
    }


# GET CURRENT USER
@app.get("/me", response_model=UserPublic)
def read_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user


# CivicFix issue routes
@app.post("/issues", status_code=201)
def create_issue(
    data: IssueCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    if current_user.role != "resident":
        raise HTTPException(403, "Only residents can report issues")

    issue = Issue(
        **data.model_dump(),
        reporter_id=current_user.id
    )

    session.add(issue)
    session.commit()
    session.refresh(issue)

    return issue


@app.get("/issues")
def get_issues(
    session: Session = Depends(get_session)
):
    issues = session.exec(select(Issue)).all()
    return issues


@app.put("/issues/{issue_id}")
def update_issue(
    issue_id: int,
    data: IssueCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    if current_user.role != "resident":
        raise HTTPException(403, "Only residents can edit issues")

    issue = session.get(Issue, issue_id)

    if issue is None:
        raise HTTPException(404, "Issue not found")

    if issue.reporter_id != current_user.id:
        raise HTTPException(403, "You can only edit your own issues")

    issue.title = data.title
    issue.description = data.description
    issue.category = data.category
    issue.location = data.location

    session.add(issue)
    session.commit()
    session.refresh(issue)

    return issue

@app.patch("/issues/{issue_id}/status")
def update_issue_status(
    issue_id: int,
    data: IssueStatusUpdate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    if current_user.role != "staff":
        raise HTTPException(403, "Only staff can update issue status")

    issue = session.get(Issue, issue_id)

    if issue is None:
        raise HTTPException(404, "Issue not found")

    issue.status = data.status

    session.add(issue)
    session.commit()
    session.refresh(issue)

    return issue

@app.post("/issues/{issue_id}/comments", status_code=201)
def create_comment(
    issue_id: int,
    data: CommentCreate,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    issue = session.get(Issue, issue_id)

    if issue is None:
        raise HTTPException(404, "Issue not found")

    comment = Comment(
        body=data.body,
        issue_id=issue_id,
        author_id=current_user.id
    )

    session.add(comment)
    session.commit()
    session.refresh(comment)

    return comment