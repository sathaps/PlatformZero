"""Users service: create and read user accounts."""
import os
from contextlib import asynccontextmanager

import psycopg
from fastapi import FastAPI, HTTPException
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from pydantic import BaseModel, Field

pool = ConnectionPool(os.environ["DATABASE_URL"], min_size=1, max_size=10, open=False)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id           BIGSERIAL PRIMARY KEY,
    handle       TEXT NOT NULL UNIQUE,
    display_name TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT now()
)
"""


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool.open(wait=True)
    with pool.connection() as conn:
        conn.execute(SCHEMA)
    yield
    pool.close()


app = FastAPI(
    title="PlatformZero users service",
    lifespan=lifespan,
    docs_url="/api/users/docs",
    openapi_url="/api/users/openapi.json",
)


class NewUser(BaseModel):
    handle: str = Field(min_length=2, max_length=30, pattern=r"^[a-zA-Z0-9_]+$")
    display_name: str | None = None


@app.get("/api/users/health")
def health():
    with pool.connection() as conn:
        conn.execute("SELECT 1")
    return {"status": "ok"}


@app.post("/api/users", status_code=201)
def create_user(user: NewUser):
    try:
        with pool.connection() as conn, conn.cursor(row_factory=dict_row) as cur:
            cur.execute(
                "INSERT INTO users (handle, display_name) VALUES (%s, %s) "
                "RETURNING id, handle, display_name, created_at",
                (user.handle, user.display_name),
            )
            return cur.fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="handle already taken")


@app.get("/api/users/{user_id}")
def get_user(user_id: int):
    with pool.connection() as conn, conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            "SELECT id, handle, display_name, created_at FROM users WHERE id = %s",
            (user_id,),
        )
        row = cur.fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="user not found")
    return row
