import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Annotated, Literal

from fastapi import Body, FastAPI, HTTPException
from pydantic import BaseModel, Field


DB_PATH = Path(__file__).with_name("todolist.db")
app = FastAPI()


class TodoCreate(BaseModel):
    contents: str = Field(min_length=1)


def connect_db() -> sqlite3.Connection:
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def to_todo(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "contents": row["contents"],
        "is_done": bool(row["is_done"]),
    }


with closing(connect_db()) as db:
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS todos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            contents TEXT NOT NULL,
            is_done INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    db.commit()


@app.get("/")
def read_root() -> dict:
    return {"messages": "FastAPI 예제입니다."}


@app.get("/todos")
def read_todos(order: Literal["ASC", "DESC"] = "ASC") -> dict:
    with closing(connect_db()) as db:
        rows = db.execute(
            f"SELECT id, contents, is_done FROM todos ORDER BY id {order}"
        ).fetchall()
    return {"todos": [to_todo(row) for row in rows]}


@app.get("/todo/{todo_id}")
def read_todo(todo_id: int) -> dict:
    with closing(connect_db()) as db:
        row = db.execute(
            "SELECT id, contents, is_done FROM todos WHERE id = ?",
            (todo_id,),
        ).fetchone()

    if row is None:
        raise HTTPException(status_code=404, detail="Todo not found")
    return to_todo(row)


@app.post("/todo", status_code=201)
def create_todo(req: TodoCreate) -> dict:
    with closing(connect_db()) as db:
        cursor = db.execute(
            "INSERT INTO todos (contents) VALUES (?)",
            (req.contents,),
        )
        row = db.execute(
            "SELECT id, contents, is_done FROM todos WHERE id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        db.commit()

    return {"todo": to_todo(row)}


@app.patch("/todo/{todo_id}")
def update_todo(
    todo_id: int,
    is_done: Annotated[bool, Body(embed=True)],
) -> dict:
    with closing(connect_db()) as db:
        cursor = db.execute(
            "UPDATE todos SET is_done = ? WHERE id = ?",
            (int(is_done), todo_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Todo not found")

        row = db.execute(
            "SELECT id, contents, is_done FROM todos WHERE id = ?",
            (todo_id,),
        ).fetchone()
        db.commit()

    return {"todo": to_todo(row)}


@app.delete("/todo/{todo_id}")
def delete_todo(todo_id: int) -> dict:
    with closing(connect_db()) as db:
        cursor = db.execute(
            "DELETE FROM todos WHERE id = ?",
            (todo_id,),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Todo not found")

        rows = db.execute(
            "SELECT id, contents, is_done FROM todos ORDER BY id"
        ).fetchall()
        db.commit()

    return {"todo": [to_todo(row) for row in rows]}



