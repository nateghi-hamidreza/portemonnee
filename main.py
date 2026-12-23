import sqlite3

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()


class NewExpense(BaseModel):
    title: str = Field(min_length=1)
    amount: float = Field(ge=0.01, le=1_000_000)
    category: str = Field(min_length=1)


def connect():
    connection = sqlite3.connect("portemonnee.db")
    connection.row_factory = sqlite3.Row
    return connection


@app.get("/")
def read_root():
    return {"message": "Welcome to Portemonnee"}


@app.get("/expenses")
def list_expenses(category: str | None = None):
    connection = connect()
    if category is None:
        rows = connection.execute(
            "SELECT id, title, amount_cents / 100.0 AS amount, category FROM expenses"
        ).fetchall()
    else:
        rows = connection.execute(
            "SELECT id, title, amount_cents / 100.0 AS amount, category FROM expenses WHERE category = ?",
            (category,),
        ).fetchall()
    connection.close()
    return [dict(row) for row in rows]


@app.get("/expenses/{expense_id}")
def get_expense(expense_id: int):
    connection = connect()
    row = connection.execute(
        "SELECT id, title, amount_cents / 100.0 AS amount, category FROM expenses WHERE id = ?",
        (expense_id,),
    ).fetchone()
    connection.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return dict(row)


@app.post("/expenses", status_code=201)
def add_expense(new_expense: NewExpense):
    connection = connect()
    cursor = connection.execute(
        "INSERT INTO expenses (title, amount_cents, category) VALUES (?, ?, ?)",
        (new_expense.title, round(new_expense.amount * 100), new_expense.category),
    )
    connection.commit()
    connection.close()
    return get_expense(cursor.lastrowid)


@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, new_data: NewExpense):
    connection = connect()
    connection.execute(
        "UPDATE expenses SET title = ?, amount_cents = ?, category = ? WHERE id = ?",
        (new_data.title, round(new_data.amount * 100), new_data.category, expense_id),
    )
    connection.commit()
    connection.close()
    return get_expense(expense_id)


@app.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int):
    connection = connect()
    cursor = connection.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
    connection.commit()
    connection.close()
    if cursor.rowcount == 0:
        raise HTTPException(status_code=404, detail="Expense not found")


@app.get("/totals")
def list_totals():
    connection = connect()
    rows = connection.execute("""
        SELECT category, SUM(amount_cents) / 100.0 AS total
        FROM expenses
        GROUP BY category
        ORDER BY total DESC
    """).fetchall()
    connection.close()
    return [dict(row) for row in rows]
