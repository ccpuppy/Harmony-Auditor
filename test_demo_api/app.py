"""Demo FastAPI application for testing API Harmony Auditor."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, EmailStr

app = FastAPI(title="Demo API", version="1.0.0")


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    age: int


class User(BaseModel):
    id: int
    name: str
    email: EmailStr
    age: int


users_db = {}


@app.get("/users", response_model=list[User])
def list_users():
    """List all users."""
    return list(users_db.values())


@app.post("/users", response_model=User, status_code=201)
def create_user(user: UserCreate):
    """Create a new user."""
    user_id = len(users_db) + 1
    new_user = User(id=user_id, **user.model_dump())
    users_db[user_id] = new_user
    return new_user


@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: int):
    """Get a user by ID."""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    return users_db[user_id]


@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    """Delete a user."""
    if user_id not in users_db:
        raise HTTPException(status_code=404, detail="User not found")
    del users_db[user_id]
    return {"message": "User deleted"}


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}